import hashlib
import json
from datetime import date, timedelta
from pathlib import Path

import duckdb
import pytest

from cardplat.recon.engine import EXPIRY_DAYS, MONETARY, Reconciler, write
from cardplat.recon.state import InvalidTransition, TxnStateMachine, allowed
from cardplat.verifier.v5_quality import score


def rows(sql):
    rel = duckdb.sql(sql)
    cols = [d[0] for d in rel.description]
    return [dict(zip(cols, r, strict=True)) for r in rel.fetchall()]


def test_e4_s1_ac1_dbt_silver_verde(pipeline_home):
    r = json.loads((pipeline_home.state / "dbt_build_silver.json").read_text())
    assert r["success"]
    assert all(x["status"] in ("success", "pass") for x in r["results"])
    models = {x["name"] for x in r["results"] if x["type"] == "model"}
    for m in models:
        assert (pipeline_home.silver / f"{m}.parquet").exists() or (
            pipeline_home.gold / f"{m}.parquet"
        ).exists()
    assert {"transactions", "presentments", "settlements", "usdc_transfers", "cards"} <= models


def test_e4_s1_ac2_una_fila_por_auth(pipeline_home):
    b = pipeline_home.bronze
    n_bronze = duckdb.sql(
        f"select count(distinct auth_id) from read_parquet('{b}/events/auth_request/*/*.parquet', "
        "union_by_name=true)"
    ).fetchall()[0][0]
    s = rows(
        f"select count(*) n, count(distinct auth_id) d from read_parquet('{pipeline_home.silver}/transactions.parquet')"
    )[0]
    assert s["n"] == s["d"] == n_bronze
    bad = duckdb.sql(
        f"select count(*) from read_parquet('{pipeline_home.silver}/transactions.parquet') "
        "where reversed and auth_status <> 'REVERSED'"
    ).fetchall()[0][0]
    assert bad == 0


def test_e5_s1_ac1_camino_feliz():
    sm = TxnStateMachine("a").to("PRESENTED", "d1").to("SETTLED", "d2")
    assert sm.state == "SETTLED" and [h[0] for h in sm.history] == ["AUTHORIZED", "PRESENTED", "SETTLED"]


@pytest.mark.parametrize("start", ["SETTLED", "REVERSED"])
def test_e5_s1_ac2_transicion_invalida(start):
    sm = TxnStateMachine("a", start=start)
    with pytest.raises(InvalidTransition):
        sm.to("PRESENTED")


def test_e5_s1_ac3_historiales_validos(pipeline_home):
    for t in rows(
        f"select history from read_parquet('{pipeline_home.lake}/recon/recon_transactions.parquet')"
    ):
        h = [x[0] for x in json.loads(t["history"])]
        assert all(allowed(a, b) for a, b in zip(h, h[1:], strict=False)), h


def test_e5_s2_ac1_match_con_regla_y_score(pipeline_home):
    ms = rows(f"select * from read_parquet('{pipeline_home.lake}/recon/recon_matches.parquet')")
    assert ms and all(m["rule"] and m["score"] is not None for m in ms)


def test_e5_s2_ac2_heuristica_sin_huerfanas_falsas(pipeline_home):
    L = pipeline_home.lake
    heur = rows(
        f"select presentment_id from read_parquet('{L}/recon/recon_matches.parquet') "
        "where rule like 'heuristic%'"
    )
    orphans_truth = {
        r["entity_id"]
        for r in rows(
            f"select entity_id from read_parquet('{pipeline_home.truth}/"
            "anomalies.parquet') where type='orphan_presentment'"
        )
    }
    assert heur
    assert not ({h["presentment_id"] for h in heur} & orphans_truth)


def test_e5_s2_ac3_propina_y_fx_clasificadas(pipeline_home):
    s = {r["type"]: r for r in score(pipeline_home)["by_type"]}
    assert s["AMOUNT_MISMATCH_TIP"]["recall"] == 1.0 and s["AMOUNT_MISMATCH_TIP"]["precision"] == 1.0
    assert s["AMOUNT_MISMATCH_FX"]["recall"] == 1.0 and s["AMOUNT_MISMATCH_FX"]["precision"] == 1.0


def test_e5_s3_ac1_settlement_short(pipeline_home):
    ex = rows(
        f"select * from read_parquet('{pipeline_home.lake}/recon/recon_exceptions.parquet') "
        "where type='SETTLEMENT_SHORT'"
    )
    truth = {
        r["entity_id"]: r["amount_minor"]
        for r in rows(
            f"select entity_id, amount_minor from read_parquet('{pipeline_home.truth}/anomalies.parquet') "
            "where type='settlement_short'"
        )
    }
    assert ex and {e["entity_id"]: e["amount_at_risk_minor"] for e in ex} == truth


def test_e5_s3_ac2_tolerancia_usdc(pipeline_home):
    ex = rows(
        f"select * from read_parquet('{pipeline_home.lake}/recon/recon_exceptions.parquet') "
        "where type='USDC_MISSING'"
    )
    assert ex
    e = ex[0]
    settle = date.fromisoformat(e["detected_on"]) - timedelta(days=3)
    early = Reconciler(pipeline_home, as_of=(settle + timedelta(days=1)).isoformat()).run()
    assert not any(x["type"] == "USDC_MISSING" and x["entity_id"] == e["entity_id"] for x in early.exceptions)
    st = {b["batch_id"]: b["usdc_status"] for b in early.batches}
    assert st[e["entity_id"]] == "AWAITING_USDC_CONFIRMATION"


def test_e5_s4_ac1_precision_recall(pipeline_home):
    s = score(pipeline_home)
    assert s["pass"], [r for r in s["by_type"] if not r["pass"]]


def test_e5_s4_ac2_reconciliar_es_idempotente(pipeline_home, tmp_path):
    p = pipeline_home.lake / "recon" / "recon_exceptions.parquet"
    h1 = hashlib.sha256(p.read_bytes()).hexdigest()
    write(pipeline_home, Reconciler(pipeline_home).run())
    assert hashlib.sha256(p.read_bytes()).hexdigest() == h1


def test_e5_s4_ac3_tardia_resuelve_sola(pipeline_home):
    late = rows(
        f"select * from read_parquet('{pipeline_home.lake}/recon/recon_exceptions.parquet') "
        "where type='LATE_PRESENTMENT' and resolution='RESOLVED_LATE_ARRIVAL'"
    )
    assert late
    e = late[0]
    auth = rows(
        f"select auth_date from read_parquet('{pipeline_home.silver}/transactions.parquet') "
        f"where auth_id='{e['auth_id']}'"
    )[0]
    before = date.fromisoformat(str(auth["auth_date"])) + timedelta(days=EXPIRY_DAYS + 1)
    assert before < date.fromisoformat(e["detected_on"])
    r1 = Reconciler(pipeline_home, as_of=before.isoformat()).run()
    assert any(
        x["type"] == "MISSING_PRESENTMENT" and x["entity_id"] == e["auth_id"] and x["status"] == "open"
        for x in r1.exceptions
    )
    r2 = Reconciler(pipeline_home).run()
    assert not any(
        x["type"] == "MISSING_PRESENTMENT" and x["entity_id"] == e["auth_id"] for x in r2.exceptions
    )
    st = {t["auth_id"]: t["state"] for t in r2.transactions}
    assert st[e["auth_id"]] in ("SETTLED", "RESOLVED_LATE_ARRIVAL") or st[e["auth_id"]].startswith(
        "EXCEPTION_"
    )
    hist = [json.loads(t["history"]) for t in r2.transactions if t["auth_id"] == e["auth_id"]][0]
    assert "RESOLVED_LATE_ARRIVAL" in [h[0] for h in hist]


def test_e5_s4_ac4_plata_en_pendiente_humano(pipeline_home):
    ex = rows(
        f"select type, status, proposal_status from read_parquet('{pipeline_home.lake}/recon/"
        "recon_exceptions.parquet')"
    )
    for e in ex:
        if e["type"] in MONETARY and e["status"] == "open":
            assert e["proposal_status"] == "pendiente_humano"
    src = Path(__file__).resolve().parents[1] / "src/cardplat/recon"
    for f in src.glob("*.py"):
        assert "_truth" not in f.read_text().replace("lake/_truth (regla dura 4)", ""), f


def test_e5_s5_ac1_replay_totales_iguales(pipeline_home):
    from cardplat.replay import replay

    m = replay(pipeline_home, "2026-12-03")
    assert m.result == "ok" and m.extra["totals_equal"]
    assert (pipeline_home.runs / m.run_id / "manifest.json").exists()
