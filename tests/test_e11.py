import os

from cardplat.agents import board_data as B
from cardplat.core.paths import REPO


def test_e11_s1_ac1_tarjetas_por_agente(agent_home):
    home, days, _ = agent_home
    cards = B.agent_cards(home)
    names = {c["agent"] for c in cards}
    assert {"Atlas", "Balanza", "Juez", "Brújula"} <= names
    for c in cards:
        assert c["state"] in ("trabajando", "ocioso", "dormido", "bloqueado", "caído")
        assert c["done_total"] >= 0 and c["usd"] >= 0
    fp = B.verifier_first_pass_rate(home)
    assert fp["days"] == len(days) and 0 <= fp["rate"] <= 1


def test_e11_s1_ac2_app_renderiza(agent_home, monkeypatch):
    from streamlit.testing.v1 import AppTest

    home, _, _ = agent_home
    monkeypatch.setenv("CARDPLAT_HOME", str(home.home))
    at = AppTest.from_file(str(REPO / "apps/board/app.py"), default_timeout=120).run()
    assert not at.exception
    labels = [m.label for m in at.metric]
    assert "PASS del Juez al primer intento" in labels and "Retrabajo (tareas reintentadas)" in labels
    assert any("pendiente_humano" in s.value for s in at.subheader)


def test_e11_s2_ac1_roi_desde_logs(agent_home):
    home, _, _ = agent_home
    r = B.roi(home)
    for k in (
        "tareas_por_dia",
        "retrabajo",
        "costo",
        "lead_time",
        "excepciones_abiertas_por_antiguedad",
        "verificador",
        "primer_intento",
    ):
        assert k in r
    assert r["lead_time"]["resueltas"] > 0 and r["lead_time"]["excepcion_a_resolucion_dias_promedio"] > 0
    src = (REPO / "src/cardplat/agents/board_data.py").read_text() + (REPO / "apps/board/app.py").read_text()
    assert "horas_ahorradas" not in src and "hours_saved" not in src
    assert os.path.exists(home.state / "agents.db")


def test_e11_s2_ac2_antes_despues(agent_home):
    home, _, _ = agent_home
    rows = {r["métrica"]: r for r in B.before_after(home)}
    det = rows["Excepciones detectadas"]
    assert det["solo_reglas"] == det["con_agentes"] > 0
    assert rows["Excepciones de plata con propuesta redactada y priorizada"]["con_agentes"] > 0
    assert rows["Resúmenes diarios con SQL por número"]["solo_reglas"] == 0
