import json
import re
import shutil

import duckdb
import yaml

from cardplat.core.paths import REPO, get_paths
from cardplat.metrics.confidence import load_dictionary, metric_values


def q(sql):
    rel = duckdb.sql(sql)
    cols = [d[0] for d in rel.description]
    return [dict(zip(cols, r, strict=True)) for r in rel.fetchall()]


def test_e2_s5_ac1_credito_en_silver(pipeline_home):
    S = pipeline_home.silver
    for t in ("statements", "payments", "credit_positions"):
        assert q(f"select count(*) n from read_parquet('{S}/{t}.parquet')")[0]["n"] > 0, t
    buckets = {
        r["dpd_bucket"]
        for r in q(f"select distinct dpd_bucket from read_parquet('{S}/credit_positions.parquet')")
    }
    assert buckets <= {"al_dia", "1-30", "31-60", "61-90", "90+"} and len(buckets) >= 3
    rel = duckdb.sql(f"select * from read_parquet('{S}/credit_positions.parquet') limit 0")
    assert all(
        str(t) == "BIGINT" for c, t in zip(rel.columns, rel.types, strict=True) if c.endswith("_minor")
    )


def test_e2_s5_ac2_bloqueo_por_mora(pipeline_home):
    S = pipeline_home.silver
    paused = {
        r["account_id"] for r in q(f"select account_id from read_parquet('{S}/credit_line_pauses.parquet')")
    }
    assert paused
    blocked = q(
        f"select c.account_id from read_parquet('{S}/ops_events.parquet') o join read_parquet('{S}/cards.parquet') c"
        " using (card_id) where o.actor = 'collections-engine' and o.reason = 'delinquency'"
    )
    # las pausas cuyo bloqueo no cayó en la DLQ por drift tienen su card_blocked de cobranza
    assert blocked and {b["account_id"] for b in blocked} <= paused
    dpd = q(f"select min(dpd) m from read_parquet('{S}/credit_line_pauses.parquet')")[0]["m"]
    assert dpd >= 30


def test_e2_s5_ac3_cuotas_exactas(pipeline_home):
    r = json.loads((pipeline_home.state / "dbt_run_results_silver.json").read_text())
    t = [x for x in r["results"] if x["unique_id"].endswith("assert_installments_sum_exact")]
    assert t and t[0]["status"] == "pass"
    assert (
        q(f"select count(*) n from read_parquet('{pipeline_home.silver}/installments.parquet')")[0]["n"] > 0
    )


def test_e4_s2_ac1_ar_nominal_vs_real(pipeline_home):
    rows = q(
        f"select * from read_parquet('{pipeline_home.gold}/rpt_ar_nominal_vs_real.parquet') order by periodo_tipo, "
        "periodo"
    )
    dias = [r for r in rows if r["periodo_tipo"] == "dia"]
    assert any(r["periodo_tipo"] == "mes" for r in rows) and len(dias) >= 2
    assert dias[0]["real_ars_minor"] == dias[0]["nominal_ars_minor"]
    assert all(r["real_ars_minor"] < r["nominal_ars_minor"] for r in dias[1:])
    assert all(r["usd_minor"] > 0 for r in rows)


def test_e4_s2_ac2_usd_por_transaccion(pipeline_home):
    S, G = pipeline_home.silver, pipeline_home.gold
    a = q(f"select sum(spend_usd_minor) s from read_parquet('{G}/fct_card_spend_daily.parquet')")[0]["s"]
    b = q(f"""select sum(s) s from (select t.auth_date, t.billing_currency,
              sum(cast(round(t.final_billing_amount_minor / pow(10, case t.billing_currency when 'CLP' then 0 else 2 end)
                  / f.official_rate * 100) as bigint)) s
              from read_parquet('{S}/transactions.parquet') t join read_parquet('{S}/fx_rates.parquet') f
                on f.date = t.auth_date and f.currency = t.billing_currency
              where t.auth_status = 'APPROVED' group by 1, 2)""")[0]["s"]
    assert a == b


def test_e4_s3_ac1_una_sola_definicion_de_activo(pipeline_home):
    compiled = pipeline_home.state / "dbt_target" / "compiled" / "cardplat" / "models"
    with_def = sorted(p.stem for p in compiled.rglob("*.sql") if "def:cliente_activo" in p.read_text())
    assert with_def == ["dim_customer"]
    pat = re.compile(r"interval\s*'?30\s*day|is_active\s*=|as\s+is_active", re.I)
    for p in (REPO / "dbt/models").rglob("*.sql"):
        if p.stem != "dim_customer":
            assert not pat.search(p.read_text()), f"{p.name} calcula 'activo' por su cuenta"


def test_e4_s3_ac1_el_test_detecta_una_segunda_definicion(tmp_path):
    fake = tmp_path / "otro_modelo.sql"
    fake.write_text("select user_id, last_txn > current_date - interval 30 day as is_active from x")
    pat = re.compile(r"interval\s*'?30\s*day|is_active\s*=|as\s+is_active", re.I)
    assert pat.search(fake.read_text())


def test_e4_s3_ac2_metadatos_gold(pipeline_home):
    sch = yaml.safe_load((REPO / "dbt/models/gold/schema.yml").read_text())
    models = {m["name"]: m for m in sch["models"]}
    sql = {p.stem for p in (REPO / "dbt/models/gold").glob("*.sql")}
    assert sql == set(models)
    for name, m in models.items():
        meta = m["config"]["meta"]
        assert m["description"] and meta["owner"] and meta["domain"] and meta["glossary"], name
    for p in pipeline_home.gold.glob("*.parquet"):
        rel = duckdb.sql(f"select * from read_parquet('{p}') limit 0")
        for c, t in zip(rel.columns, rel.types, strict=True):
            if c.endswith("_minor"):
                assert str(t) == "BIGINT", (p.name, c, t)


def test_e4_s4_ac1_metricas_con_sql_y_confianza(pipeline_home):
    ms = metric_values(pipeline_home)
    assert len(ms) == len(load_dictionary()) >= 5
    for m in ms:
        assert m["error"] is None and m["value"] is not None and m["sql"] and m["owner"]
        assert 0 <= m["confidence"] <= 1
        assert abs(m["confidence"] - m["quality_pass_rate"] * m["reconciled_rate"]) < 1e-3


def test_e4_s4_ac2_confianza_baja_si_falla_calidad(pipeline_home, tmp_path):
    home = tmp_path / "h"
    shutil.copytree(pipeline_home.home, home, ignore=shutil.ignore_patterns("*.duckdb", "dbt_logs"))
    p2 = get_paths(home)
    before = {m["name"]: m["confidence"] for m in metric_values(p2)}
    f = p2.state / "dbt_run_results_silver.json"
    rr = json.loads(f.read_text())
    for r in rr["results"]:
        if r["unique_id"].startswith("test.cardplat.not_null_transactions_billing_amount_minor"):
            r["failures"], r["status"] = 500, "fail"
    f.write_text(json.dumps(rr))
    after = {m["name"]: m["confidence"] for m in metric_values(p2)}
    assert after["tasa_aprobacion"] < before["tasa_aprobacion"]
    assert after["mora_30_mas"] == before["mora_30_mas"]  # no usa transactions
