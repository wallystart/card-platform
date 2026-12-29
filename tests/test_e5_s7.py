"""E5-S7: an increment that arrives after the presentment. The tests go through the conciliator."""

import json
import shutil

import pyarrow.parquet as pq
import pytest

from cardplat import cli
from cardplat.core.paths import get_paths
from cardplat.recon.engine import Reconciler

CASE_PRESENTMENT = "859fecfa-9530-44e1-8b02-fc0d36fff25e"
CASE_AUTH = "eda6ed83-0dfc-422e-aeb3-2da7f94dd7a7"


@pytest.fixture(scope="module")
def seed42(tmp_path_factory):
    home = tmp_path_factory.mktemp("seed42")
    rc = cli.main(
        ["--home", str(home), "run", "--seed", "42", "--users", "2000", "--days", "7", "--run-id", "s42"]
    )
    assert rc == 0
    return get_paths(home)


def _case(res):
    exc = [e for e in res.exceptions if e["entity_id"] == CASE_PRESENTMENT]
    match = next(m for m in res.matches if m["presentment_id"] == CASE_PRESENTMENT)
    txn = next(t for t in res.transactions if t["auth_id"] == CASE_AUTH)
    return exc, match, txn


def test_e5_s7_ac1_pendiente_al_corte_del_dia(seed42):
    exc, match, txn = _case(Reconciler(seed42, "2026-12-03").run())
    assert match["outcome"] == "pending_increment" and match["auth_id"] == CASE_AUTH
    assert [(e["type"], e["status"], e["proposal_status"]) for e in exc] == [
        ("LATE_INCREMENT", "pending", "no_aplica")
    ]
    assert txn["state"] == "EXCEPTION_LATE_INCREMENT"


def test_e5_s7_ac2_resuelto_cuando_llega(seed42):
    exc, match, txn = _case(Reconciler(seed42, "2026-12-04").run())
    assert match["outcome"] == "exact"
    assert [(e["type"], e["status"], e["resolution"]) for e in exc] == [
        ("LATE_INCREMENT", "resolved", "RESOLVED_LATE_ARRIVAL")
    ]
    states = [s for s, _ in json.loads(txn["history"])]
    assert states[:5] == [
        "AUTHORIZED",
        "PRESENTED",
        "EXCEPTION_LATE_INCREMENT",
        "RESOLVED_LATE_ARRIVAL",
        "SETTLED",
    ]


def test_e5_s7_ac3_sin_incremento_es_excepcion(seed42, tmp_path):
    dst = tmp_path / "h"
    shutil.copytree(seed42.home, dst, ignore=shutil.ignore_patterns("*.duckdb", "dbt_target", "dbt_logs"))
    home = get_paths(dst)
    p = home.silver / "transactions.parquet"
    tbl = pq.read_table(p)
    rows = tbl.to_pylist()
    for r in rows:
        if r["auth_id"] == CASE_AUTH:  # the increment never arrives
            r["final_txn_amount_minor"] -= r["incremental_txn_minor"]
            r["final_billing_amount_minor"] -= r["incremental_billing_minor"]
            r["incremental_txn_minor"] = r["incremental_billing_minor"] = 0
            r["incremental_last_ts"] = None
    pq.write_table(tbl.from_pylist(rows, schema=tbl.schema), p)
    exc, match, _ = _case(Reconciler(home, "2026-12-04").run())
    types = {e["type"] for e in exc}
    assert "LATE_INCREMENT" not in types
    assert types & {"AMOUNT_MISMATCH_TIP", "AMOUNT_MISMATCH_UNEXPLAINED"}


def test_e5_s7_ac4_caso_en_la_verdad(seed42):
    truth = [
        t
        for t in pq.read_table(seed42.truth / "anomalies.parquet").to_pylist()
        if t["entity_id"] == CASE_PRESENTMENT
    ]
    assert len(truth) == 1 and truth[0]["type"] == "incremental_after_midnight"
    detail = json.loads(truth[0]["detail"])
    assert (
        detail == {"auth_id": CASE_AUTH, "incremental_day": "2026-12-04"} and truth[0]["day"] == "2026-12-03"
    )


def test_e5_s7_ac5_ventana_por_mcc(seed42):
    from cardplat.recon.engine import load_increment_windows

    assert load_increment_windows() == {"4121": 1}
    exc, match, _ = _case(Reconciler(seed42, "2026-12-03", increment_windows={"4121": 0}).run())
    assert match["outcome"] != "pending_increment"
    types = {e["type"] for e in exc}
    assert "LATE_INCREMENT" not in types and types & {"AMOUNT_MISMATCH_TIP", "AMOUNT_MISMATCH_UNEXPLAINED"}
