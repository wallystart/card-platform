"""E2-S8 ambiguous anomalies, E5-S6 the conciliator does not guess, E9-S5 AC-2 wrong matches in V5."""

import json
import shutil

import duckdb
import pyarrow.parquet as pq

from cardplat.core.money import convert_minor
from cardplat.core.paths import get_paths
from cardplat.synth.generator import AMBIGUOUS_TYPES
from cardplat.verifier import checks as K
from cardplat.verifier.v5_quality import score

AMB_MATCH = {"ambiguous_twin_purchase", "ambiguous_partial_presentments", "ambiguous_multi_candidate"}
AMB_MATCH |= {"late_out_of_window"}


def _rows(sql):
    rel = duckdb.sql(sql)
    cols = [d[0] for d in rel.description]
    return [dict(zip(cols, r, strict=True)) for r in rel.fetchall()]


def _truth(home, types):
    t = pq.read_table(home.truth / "anomalies.parquet").to_pylist()
    return [{**x, "detail": json.loads(x["detail"])} for x in t if x["type"] in types]


def _silver(home, name):
    return {r[next(iter(r))]: r for r in _rows(f"select * from read_parquet('{home.silver}/{name}.parquet')")}


def test_e2_s8_ac1_cinco_tipos_con_candidatos(pipeline_home):
    t = _truth(pipeline_home, set(AMBIGUOUS_TYPES))
    assert {x["type"] for x in t} == set(AMBIGUOUS_TYPES)
    for x in t:
        if x["type"] in AMB_MATCH:
            assert x["detail"]["true_auth_id"] in x["detail"]["auth_ids"]
    links = dict(
        duckdb.sql(
            f"select presentment_id, auth_id from read_parquet('{pipeline_home.truth}/presentment_links.parquet')"
        ).fetchall()
    )
    assert all(links[x["entity_id"]] == x["detail"]["true_auth_id"] for x in t if x["type"] in AMB_MATCH)


def test_e2_s8_ac2_casos_bien_formados(pipeline_home):
    pres = {
        r["presentment_id"]: r
        for r in _rows(f"select * from read_parquet('{pipeline_home.silver}/presentments.parquet')")
    }
    txns = {
        r["auth_id"]: r
        for r in _rows(f"select * from read_parquet('{pipeline_home.silver}/transactions.parquet')")
    }
    fx = {
        (str(r["date"]), r["currency"]): r["official_rate"]
        for r in _rows(f"select * from read_parquet('{pipeline_home.silver}/fx_rates.parquet')")
    }
    t = _truth(pipeline_home, set(AMBIGUOUS_TYPES))
    for x in (x for x in t if x["type"] == "ambiguous_twin_purchase"):
        a, b = (txns[i] for i in x["detail"]["auth_ids"])
        for k in ("card_id", "merchant_id", "final_txn_amount_minor", "auth_date"):
            assert a[k] == b[k], k
        assert pres[x["entity_id"]]["auth_ref"] in ("", None)
    for x in (x for x in t if x["type"] == "ambiguous_partial_presentments"):
        ps = [pres[i] for i in x["detail"]["presentment_ids"]]
        a = txns[x["detail"]["true_auth_id"]]
        assert len(ps) == 2 and sum(p["txn_amount_minor"] for p in ps) == a["final_txn_amount_minor"]
        assert sum(p["billing_amount_minor"] for p in ps) == a["final_billing_amount_minor"]
    sides = set()
    for x in (x for x in t if x["type"] == "fx_tolerance_edge"):
        p = pres[x["entity_id"]]
        d = str(p["presentment_date"])
        expected, _ = convert_minor(
            p["txn_amount_minor"], p["txn_currency"], p["billing_currency"],
            fx[(d, p["txn_currency"])], fx[(d, p["billing_currency"])],
        )  # fmt: skip
        gap = abs(p["billing_amount_minor"] - expected)
        assert gap == (1 if x["detail"]["side"] == "inside" else 2)
        sides.add(x["detail"]["side"])
    assert sides == {"inside", "outside"}


def _exc(home):
    return _rows(f"select * from read_parquet('{home.lake}/recon/recon_exceptions.parquet')")


def test_e5_s6_ac1_ambiguas_en_pendiente_humano(pipeline_home):
    exc = {e["entity_id"]: e for e in _exc(pipeline_home) if e["type"] == "AMBIGUOUS"}
    matches = {
        r["presentment_id"]: r
        for r in _rows(f"select * from read_parquet('{pipeline_home.lake}/recon/recon_matches.parquet')")
    }
    states = {
        r["auth_id"]: r["state"]
        for r in _rows(f"select * from read_parquet('{pipeline_home.lake}/recon/recon_transactions.parquet')")
    }
    t = _truth(pipeline_home, AMB_MATCH)
    assert t
    for x in t:
        e = exc[x["entity_id"]]
        ev = json.loads(e["evidence"])
        assert x["detail"]["true_auth_id"] in ev["candidatos"]
        assert e["proposal_status"] == "pendiente_humano" and e["status"] == "open"
        assert (
            matches[x["entity_id"]]["outcome"] == "ambiguous" and matches[x["entity_id"]]["auth_id"] is None
        )
        for a in x["detail"]["auth_ids"]:
            assert states[a] == "EXCEPTION_AMBIGUOUS"
    missing = {e["entity_id"] for e in _exc(pipeline_home) if e["type"] == "MISSING_PRESENTMENT"}
    assert not missing & {a for x in t for a in x["detail"]["auth_ids"]}


def test_e5_s6_ac2_cero_matches_equivocados(pipeline_home):
    links = score(pipeline_home)["links"]
    assert links["matches_definitivos"] > 0 and links["matches_equivocados"] == 0


def test_e5_s6_ac3_borde_fx_tal_cual(pipeline_home):
    by = {}
    for e in _exc(pipeline_home):
        by.setdefault(e["entity_id"], set()).add(e["type"])
    for x in _truth(pipeline_home, {"fx_tolerance_edge"}):
        want = "AMOUNT_MISMATCH_FX" if x["detail"]["side"] == "inside" else "AMOUNT_MISMATCH_UNEXPLAINED"
        assert by[x["entity_id"]] == {want}


def test_e5_s6_ac4_v2_cierra_con_ambiguas(pipeline_home):
    assert any(e["type"] == "AMBIGUOUS" for e in _exc(pipeline_home))
    c = K.v2_money(pipeline_home)
    assert c.status == "PASS", c.evidence["problemas"]


def test_e9_s5_ac2_match_cambiado_es_equivocado(pipeline_home, tmp_path):
    dst = tmp_path / "h"
    shutil.copytree(
        pipeline_home.home, dst, ignore=shutil.ignore_patterns("*.duckdb", "dbt_target", "dbt_logs")
    )
    home = get_paths(dst)
    p = home.lake / "recon/recon_matches.parquet"
    rows = pq.read_table(p).to_pylist()
    i = next(i for i, r in enumerate(rows) if r["outcome"] == "exact")
    j = next(j for j, r in enumerate(rows) if r["outcome"] == "exact" and r["auth_id"] != rows[i]["auth_id"])
    rows[i]["auth_id"] = rows[j]["auth_id"]
    pq.write_table(pq.read_table(p).from_pylist(rows, schema=pq.read_table(p).schema), p)
    links = score(home)["links"]
    assert links["matches_equivocados"] == 1
    assert links["ejemplos_equivocados"][0]["presentment_id"] == rows[i]["presentment_id"]


def test_e9_s5_ac3_ambigua_diaria_por_candidatos(pipeline_home, tmp_path):
    from cardplat.verifier.v5_quality import score_precision_only

    dst = tmp_path / "h"
    shutil.copytree(
        pipeline_home.home, dst, ignore=shutil.ignore_patterns("*.duckdb", "dbt_target", "dbt_logs")
    )
    home = get_paths(dst)
    amb = lambda: next(r for r in score_precision_only(home)["by_type"] if r["type"] == "AMBIGUOUS")  # noqa: E731
    assert amb()["precision"] == 1.0
    p = home.lake / "recon/recon_exceptions.parquet"
    tbl = pq.read_table(p)
    rows = tbl.to_pylist()
    i = next(i for i, r in enumerate(rows) if r["type"] == "AMBIGUOUS")
    ev = json.loads(rows[i]["evidence"])
    ev["candidatos"] = ["no-es-la-verdadera"]
    rows[i]["evidence"] = json.dumps(ev)
    pq.write_table(tbl.from_pylist(rows, schema=tbl.schema), p)
    assert amb()["precision"] < 1.0


def test_e9_s5_ac4_match_equivocado_da_fail(pipeline_home, tmp_path):
    dst = tmp_path / "h"
    shutil.copytree(
        pipeline_home.home, dst, ignore=shutil.ignore_patterns("*.duckdb", "dbt_target", "dbt_logs")
    )
    home = get_paths(dst)
    assert score(home)["pass"]
    p = home.lake / "recon/recon_matches.parquet"
    tbl = pq.read_table(p)
    rows = tbl.to_pylist()
    i = next(i for i, r in enumerate(rows) if r["outcome"] == "exact")
    j = next(j for j, r in enumerate(rows) if r["outcome"] == "exact" and r["auth_id"] != rows[i]["auth_id"])
    rows[i]["auth_id"] = rows[j]["auth_id"]
    pq.write_table(tbl.from_pylist(rows, schema=tbl.schema), p)
    s = score(home)
    assert not s["pass"] and all(r["pass"] is not False for r in s["by_type"])
    assert K.v5_quality(home).status == "FAIL"
