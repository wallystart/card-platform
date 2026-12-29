import json

import duckdb
import pyarrow.parquet as pq
import yaml

from cardplat.core.paths import REPO
from cardplat.ingest import contracts as C
from cardplat.ingest.bronze import Ingestor
from cardplat.synth.pan import find_pans, make_pan
from cardplat.tokenvault.vault import TokenVault


def _landing_events(paths):
    for p in sorted((paths.landing / "internal/events").rglob("*.jsonl")):
        for line in p.read_text().splitlines():
            yield json.loads(line)


def test_e3_s1_ac1_eventos_cumplen_contrato(pipeline_home):
    n = 0
    for e in _landing_events(pipeline_home):
        c, v = C.contract_for(e["event_type"]), e["schema_version"]
        info = C.version_info("events", c, v)
        if info["accepted"]:
            assert not C.errors("events", c, v, e), e
            n += 1
        else:
            assert C.errors("events", c, "v1", e)
    assert n > 1000


def test_e3_s1_ac2_registro_completo():
    reg = yaml.safe_load((REPO / "contracts/registry.yaml").read_text())
    compat = set()
    for kind in ("events", "files"):
        for name, c in reg[kind].items():
            assert c["owner"] and c["domain"], name
            for v in c["versions"]:
                assert (REPO / "contracts" / kind / name / f"{v}.json").exists()
                compat.add(c["versions"][v]["compatibility"])
    assert {"backward", "breaking"} <= compat


def test_e3_s2_ac1_token_estable(tmp_path):
    import random

    pan = make_pan(random.Random(1))
    a = TokenVault(tmp_path / "a.db", key=b"k1").tokenize(pan)
    b = TokenVault(tmp_path / "b.db", key=b"k1").tokenize(pan)
    c = TokenVault(tmp_path / "c.db", key=b"k2").tokenize(pan)
    assert a == b and a["pan_token"] != c["pan_token"]
    assert a["last4"] == pan[-4:] and a["bin"] == pan[:6]


def test_e3_s2_ac2_bronze_sin_pan(pipeline_home):
    leaks = []
    for p in pipeline_home.bronze.rglob("*.parquet"):
        t = pq.read_table(p)
        for col in t.column_names:
            text = "\n".join(str(v) for v in t.column(col).to_pylist() if v is not None)
            if find_pans(text):
                leaks.append(f"{p}:{col}")
    assert not leaks
    toks = duckdb.sql(
        f"select pan_token from read_parquet('{pipeline_home.bronze}/card_tokens/*/*.parquet')"
    ).fetchall()
    assert toks and all(t[0].startswith("tok_") and not find_pans(t[0]) for t in toks)


def _count(paths, table):
    return duckdb.sql(
        f"select count(*), count(distinct event_id) from read_parquet("
        f"'{paths.bronze}/events/{table}/*/*.parquet', union_by_name=true)"
    ).fetchall()[0]


def test_e3_s3_ac1_reingesta_idempotente(pipeline_home):
    before = {t: _count(pipeline_home, t) for t in ["auth_request", "reversal", "ops_event"]}
    day = "2026-12-03"
    Ingestor(pipeline_home, "reingest").day(day)
    Ingestor(pipeline_home, "reingest2").day(day)
    after = {t: _count(pipeline_home, t) for t in before}
    assert before == after
    assert all(n == d for n, d in after.values())


def test_e3_s3_ac2_drift_a_dlq_con_alerta(pipeline_home):
    dlq = [
        json.loads(x)
        for p in pipeline_home.dlq.glob("date=*/events.jsonl")
        for x in p.read_text().splitlines()
    ]
    drift = [d for d in dlq if d["reason"] == "schema_drift_incompatible"]
    assert drift and all(d["contract"] == "ops_event" and d["version"] == "v2" for d in drift)
    alerts = [a for p in (pipeline_home.dlq / "alerts").glob("*.json") for a in json.loads(p.read_text())]
    assert sum(a["count"] for a in alerts) == len(drift)
    assert all(a["for_agent"] == "Lupa" and "block_reason" in a["unexpected_fields"] for a in alerts)


def test_e3_s3_ac3_duplicado_entre_regiones(pipeline_home):
    truth = pq.read_table(pipeline_home.truth / "anomalies.parquet").to_pylist()
    dup_ids = {t["entity_id"] for t in truth if t["type"] == "cross_region_duplicate_event"}
    dropped = duckdb.sql(
        f"select event_id from read_parquet('{pipeline_home.bronze}/_dedupe/*/*.parquet')"
    ).fetchall()
    assert {d[0] for d in dropped} == dup_ids
    tables = ",".join(f"'{p}'" for p in pipeline_home.bronze.glob("events/*/*/*.parquet"))
    rows = duckdb.sql(
        f"select event_id, count(*) n from read_parquet([{tables}], union_by_name=true) "
        "group by 1 having n > 1"
    ).fetchall()
    assert not rows
