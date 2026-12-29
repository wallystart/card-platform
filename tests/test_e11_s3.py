from cardplat.core.paths import REPO
from cardplat.metrics.business import business_data


def test_e11_s3_ac1_kpis_con_sql_y_confianza(pipeline_home):
    d = business_data(pipeline_home)
    assert len(d["kpis"]) == 6
    assert all(m["sql"] and 0 <= m["confidence"] <= 1 for m in d["metrics"])
    assert d["confidence"]["confidence"] > 0


def test_e11_s3_ac2_escenarios_y_render(pipeline_home, agent_home, monkeypatch):
    d = business_data(pipeline_home)
    base = [r[1] for r in d["scenarios"]["base"]["ar_fx"]]
    dev = [r[1] for r in d["scenarios"]["ar_devaluation_shock"]["ar_fx"]]
    assert dev[4] / dev[3] >= 1.29 and abs(base[4] / base[3] - 1) < 0.01
    assert any(x["field"] == "initial_line_minor" for x in d["scenarios"]["ar_devaluation_shock"]["diffs"])
    from streamlit.testing.v1 import AppTest

    home, _, _ = agent_home  # la corrida agéntica construye gold cada día (Forja: dbt_gold)
    monkeypatch.setenv("CARDPLAT_HOME", str(home.home))
    at = AppTest.from_file(str(REPO / "apps/board/app.py"), default_timeout=180).run()
    assert not at.exception
    assert any("Confianza global" in m.label for m in at.metric)
