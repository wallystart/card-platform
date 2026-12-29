import csv
import hashlib
import json
from collections import Counter, defaultdict
from datetime import date

import pyarrow.parquet as pq
import pytest

from cardplat.synth.generator import AMBIGUOUS_TYPES, ANOMALY_TYPES, generate
from cardplat.synth.pan import find_pans

KW = dict(seed=11, users=300, days=4)


@pytest.fixture(scope="module")
def lake(tmp_path_factory):
    root = tmp_path_factory.mktemp("g") / "lake"
    counts = generate(root, **KW)
    return root, counts


def _events(root):
    out = []
    for p in sorted((root / "landing/internal/events").rglob("*.jsonl")):
        out += [json.loads(line) for line in p.read_text().splitlines()]
    return out


def _truth(root):
    return pq.read_table(root / "_truth/anomalies.parquet").to_pylist()


def _csvs(root, prefix):
    rows = []
    for p in sorted((root / "landing/network").glob(f"{prefix}_*.csv")):
        rows += list(csv.DictReader(p.open()))
    return rows


def _tree_hash(root):
    h = hashlib.sha256()
    for p in sorted(root.rglob("*")):
        if p.is_file():
            h.update(str(p.relative_to(root)).encode())
            h.update(p.read_bytes())
    return h.hexdigest()


def test_e2_s1_ac1_entidades_y_monedas(lake):
    root, c = lake
    assert c["users"] == c["cards"] == 300
    progs = json.loads((root / "landing/reference/programs.json").read_text())
    by_prog = {p["program_id"]: p for p in progs.values()}
    for line in (root / "landing/internal/entities/accounts.jsonl").read_text().splitlines():
        a = json.loads(line)
        assert a["currency"] == by_prog[a["program_id"]]["billing_currency"]


def test_e2_s1_ac2_sin_emision_local_usd(lake):
    root, _ = lake
    users = {
        json.loads(x)["user_id"]: json.loads(x)
        for x in (root / "landing/internal/entities/users.jsonl").read_text().splitlines()
    }
    accs = [
        json.loads(x) for x in (root / "landing/internal/entities/accounts.jsonl").read_text().splitlines()
    ]
    cl = [a for a in accs if users[a["user_id"]]["country"] in ("CL", "PE")]
    assert cl and all(a["currency"] == "USD" for a in cl)


def test_e2_s2_ac1_request_tiene_response(lake):
    ev = _events(lake[0])
    req = {e["auth_id"] for e in ev if e["event_type"] == "auth_request"}
    resp = {e["auth_id"] for e in ev if e["event_type"] == "auth_response"}
    assert req == resp
    for e in ev:
        for k, v in e.items():
            if k.endswith("_minor"):
                assert isinstance(v, int)


def test_e2_s2_ac2_picos_delivery(lake):
    hours = Counter(int(e["event_ts"][11:13]) for e in _events(lake[0]) if e["event_type"] == "auth_request")
    assert hours[12] + hours[13] > hours[7] + hours[8]
    assert hours[20] + hours[21] > hours[7] + hours[8]


def test_e2_s3_ac1_liquidacion_cierra(lake):
    root, _ = lake
    short = {t["entity_id"] for t in _truth(root) if t["type"] == "settlement_short"}
    agg = defaultdict(lambda: [0, 0])
    for p in _csvs(root, "presentments"):
        agg[p["batch_id"]][0] += int(p["billing_amount_minor"])
        agg[p["batch_id"]][1] += int(p["interchange_fee_minor"])
    for s in _csvs(root, "settlement"):
        g, f = agg[s["batch_id"]]
        assert int(s["gross_minor"]) == g and int(s["fees_minor"]) == f
        assert (int(s["net_minor"]) == g - f) == (s["batch_id"] not in short)


def test_e2_s3_ac2_lag_normal(lake):
    root, _ = lake
    late = {t["entity_id"] for t in _truth(root) if t["type"] == "late_presentment"}
    ev = _events(root)
    approval = {
        e["approval_code"]: e["auth_id"] for e in ev if e["event_type"] == "auth_response" and e["approved"]
    }
    lags = []
    for p in _csvs(root, "presentments"):
        aid = approval.get(p["auth_ref"])
        if aid and aid not in late:
            lags.append((date.fromisoformat(p["presentment_date"]) - date.fromisoformat(p["txn_date"])).days)
    assert lags and max(lags) <= 3 and min(lags) >= 0


def test_e2_s4_ac1_usdc_por_lote(lake):
    root, _ = lake
    t = _truth(root)
    missing = {x["entity_id"] for x in t if x["type"] == "usdc_missing"}
    diff = {x["entity_id"] for x in t if x["type"] == "usdc_amount_diff"}
    transfers = [
        json.loads(x) for p in (root / "landing/usdc").rglob("*.jsonl") for x in p.read_text().splitlines()
    ]
    by_memo = Counter(x["memo"].split(":", 1)[1] for x in transfers)
    amt = {x["memo"].split(":", 1)[1]: x["amount_units"] for x in transfers}
    for s in _csvs(root, "settlement"):
        if s["rail"] != "usdc":
            continue
        b = s["batch_id"]
        if b in missing:
            assert by_memo[b] == 0
        else:
            assert by_memo[b] == 1
            assert (amt[b] == int(s["net_minor"]) * 10_000) == (b not in diff)


def test_e2_s6_ac1_ops_con_actor_y_motivo(lake):
    ops = [
        e
        for e in _events(lake[0])
        if e["event_type"] in ("card_blocked", "card_unblocked", "manual_adjustment")
    ]
    assert ops
    for e in ops:
        assert e["actor"] and (e.get("reason") or e.get("block_reason"))
        if e["event_type"] == "manual_adjustment":
            assert isinstance(e["amount_minor"], int) and len(e["currency"]) == 3


def test_e2_s7_ac1_determinista(tmp_path):
    generate(tmp_path / "a", **KW)
    generate(tmp_path / "b", **KW)
    assert _tree_hash(tmp_path / "a") == _tree_hash(tmp_path / "b")


def test_e2_s7_ac2_verdad_coincide_con_archivos(lake):
    root, _ = lake
    t = Counter(x["type"] for x in _truth(root))
    ev = _events(root)
    regions = defaultdict(set)
    for e in ev:
        regions[e["event_id"]].add(e["region"])
    assert sum(1 for r in regions.values() if len(r) == 2) == t["cross_region_duplicate_event"]
    drift_ids = {e["event_id"] for e in ev if e.get("schema_version") == "v2" and "block_reason" in e}
    assert len(drift_ids) == t["schema_drift"]
    pres = _csvs(root, "presentments")
    keys = Counter((p["auth_ref"], p["pan"], p["billing_amount_minor"]) for p in pres if p["auth_ref"])
    # duplicadas: misma presentación con otro id (las sin referencia no se pueden contar así)
    with_ref = sum(n - 1 for n in keys.values())
    assert 0 < with_ref <= t["duplicate_presentment"]
    usd_batches = {s["batch_id"] for s in _csvs(root, "settlement") if s["rail"] == "usdc"}
    memos = {
        json.loads(x)["memo"].split(":", 1)[1]
        for p in (root / "landing/usdc").rglob("*.jsonl")
        for x in p.read_text().splitlines()
    }
    assert len(usd_batches - memos) == t["usdc_missing"]


def test_e2_s7_ac3_sin_pan_fuera_de_network(lake):
    root, _ = lake
    found = []
    for p in root.rglob("*"):
        if (
            p.is_file()
            and "network" not in p.relative_to(root).parts
            and p.suffix in (".jsonl", ".csv", ".json")
        ):
            if find_pans(p.read_text()):
                found.append(str(p))
    assert not found
    # y sí hay PAN en la zona de red (la prueba no es vacía)
    assert find_pans((root / "landing/network").glob("card_issuance_*.csv").__next__().read_text())


def test_e2_s7_ac4_doce_tipos(lake):
    # the twelve types of E2-S7, plus the ambiguous ones of E2-S8
    assert set(x["type"] for x in _truth(lake[0])) == set(ANOMALY_TYPES) | set(AMBIGUOUS_TYPES)


def test_e2_s2_incremental_auth_same_day(tmp_path):
    """An incremental authorization is on the day of its authorization: the presentment includes it.

    Seed 42 with 2000 users had a ride whose incremental event fell after midnight (found on 2026-12-03)."""
    generate(tmp_path, seed=42, users=2000, days=7)
    events = _events(tmp_path)
    day = {e["auth_id"]: e["event_ts"][:10] for e in events if e["event_type"] == "auth_request"}
    inc = [e for e in events if e["event_type"] == "incremental_auth"]
    assert inc and all(e["event_ts"][:10] == day[e["auth_id"]] for e in inc)
