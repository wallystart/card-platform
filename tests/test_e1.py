import json

import pytest
import yaml
from hypothesis import given, settings
from hypothesis import strategies as st

from cardplat.playbooks.models import PLAYBOOKS, PlaybookError, load_client, load_clients, load_markets
from cardplat.playbooks.resolver import resolve, resolve_all, write_resolutions
from cardplat.playbooks.scenarios import (
    fx_and_inflation,
    list_scenarios,
    load_scenario,
    markets_at,
    scenario_diff,
    write_scenario_diffs,
)


@pytest.fixture(scope="module")
def ms():
    return load_markets()


@pytest.fixture(scope="module")
def qb():
    return load_clients()["QuickBite"]


def test_e1_s1_ac1_yaml_invalido_mensaje_claro(tmp_path):
    (tmp_path / "markets").mkdir()
    d = yaml.safe_load((PLAYBOOKS / "markets/AR.yaml").read_text())
    d["fx_regime"].pop("official_rate")
    d["inflation_monthly_pct"] = -1
    (tmp_path / "markets/XX.yaml").write_text(yaml.safe_dump(d))
    with pytest.raises(PlaybookError) as e:
        load_markets(tmp_path)
    assert "XX.yaml" in str(e.value) and "inflation_monthly_pct" in str(e.value)
    assert "official_rate" in str(e.value)


def test_e1_s1_ac2_cinco_mercados_validan(ms):
    assert {"AR", "MX", "CO", "BR", "GLOBAL"} <= set(ms)
    for p in (PLAYBOOKS / "markets").glob("*.yaml"):
        assert "SINTÉTICO" in p.read_text()


def test_e1_s2_ac1_cliente_valida(qb):
    assert qb.client == "QuickBite" and qb.target_countries


def test_e1_s2_ac2_campo_desconocido_falla(tmp_path):
    d = yaml.safe_load((PLAYBOOKS / "clients/QuickBite.yaml").read_text())
    d["campo_raro"] = 1
    p = tmp_path / "c.yaml"
    p.write_text(yaml.safe_dump(d))
    with pytest.raises(PlaybookError, match="campo_raro"):
        load_client(p)


def test_e1_s3_ac1_ar_controlado_usd_bloquea(ms, qb):
    r = resolve(qb, ms["AR"], ms)
    c = {x.code: x.severity for x in r.conflicts}
    assert c["FX_PRICING_IN_CONTROLLED_MARKET"] == "block"
    assert r.config.status == "blocked" and r.config.billing_currency == "ARS"


def test_e1_s3_ac2_sin_emision_local_va_a_global(ms, qb):
    r = resolve(qb, ms["CL"], ms)
    assert r.config.market == "GLOBAL" and r.config.settlement_rail == "usdc"
    assert r.config.billing_currency == "USD"
    assert "NO_LOCAL_ISSUING_USE_GLOBAL" in r.config.conflicts


@settings(max_examples=150, deadline=None)
@given(
    apr=st.floats(1, 300),
    cap=st.one_of(st.none(), st.floats(5, 200)),
    metric=st.sampled_from(["CFT", "CAT", "APR", "EA", "CET"]),
)
def test_e1_s3_ac3_propiedad_nunca_supera_tope(apr, cap, metric):
    ms = load_markets()
    qb = load_clients()["QuickBite"].model_copy(update={"apr_pct": apr})
    m = ms["CO"].model_copy(update={"max_rate_cap_pct": cap, "cost_disclosure_metric": metric})
    cfg = resolve(qb, m, ms).config
    if cap is not None:
        assert cfg.disclosed_rate_pct <= cap + 1e-6


def test_e1_s3_ac4_escribe_resueltos(tmp_path, ms, qb):
    write_resolutions(resolve_all(qb, ms), tmp_path)
    assert len(list(tmp_path.glob("QuickBite_*.yaml"))) == len(qb.target_countries)
    assert "QuickBite_AR" in json.loads((tmp_path / "conflicts.json").read_text())


def test_e1_s4_ac1_diff_por_escenario(tmp_path, ms, qb):
    res = write_scenario_diffs(qb, ms, 7, tmp_path)
    assert set(res) == set(list_scenarios())
    for name in ["ar_cepo_on", "ar_cepo_off", "ar_devaluation_shock", "inflation_spike"]:
        assert res[name]["diffs"], name
        assert (tmp_path / f"{name}.md").exists()


def test_e1_s4_ac2_devaluacion_salta(ms):
    fx, _ = fx_and_inflation(ms, load_scenario("ar_devaluation_shock"), "2026-12-01", 7, 1)
    ar = [r["official_rate"] for r in fx if r["country"] == "AR"]
    assert ar[4] / ar[3] >= 1.29


def test_e1_s4_ac3_cepo_on_aparece_despues(ms, qb):
    sc = load_scenario("ar_cepo_on")
    before = resolve(qb, markets_at(ms, sc, 2)["AR"], ms).config.conflicts
    after = resolve(qb, markets_at(ms, sc, 3)["AR"], ms).config.conflicts
    assert "FX_PRICING_IN_CONTROLLED_MARKET" not in before
    assert "FX_PRICING_IN_CONTROLLED_MARKET" in after
    assert scenario_diff(qb, ms, sc, 7)["diffs"]
