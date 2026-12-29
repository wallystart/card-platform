import json
import os
import subprocess
import sys

import httpx
import pytest

from cardplat.catalog.build import build_catalog, impact
from cardplat.core.paths import REPO

OM_URL = os.environ.get("OM_URL", "http://localhost:18585")


@pytest.fixture(scope="module")
def cat(pipeline_home):
    return build_catalog(pipeline_home)


def _om_up():
    try:
        return httpx.get(f"{OM_URL}/api/v1/system/version", timeout=3).status_code == 200
    except httpx.HTTPError:
        return False


def test_e7_s1_ac1_catalogo_propio(cat, pipeline_home):
    out = pipeline_home.state / "catalog"
    assert (out / "catalog.json").exists() and (out / "index.html").exists()
    assert cat["assets"] and cat["lineage"] and cat["domains"] and cat["glossary"] and cat["owners"]
    assert {a["layer"] for a in cat["assets"]} >= {
        "landing",
        "bronze",
        "silver",
        "gold",
        "recon",
        "metric",
        "dashboard",
    }


def test_e7_s1_ac2_openmetadata_responde():
    if not _om_up():
        pytest.skip("OpenMetadata (Gilbert) no accesible por el túnel")
    assert httpx.get(f"{OM_URL}/api/v1/system/version").json()["version"].startswith("2.")


def test_e7_s2_ac1_gold_completo(cat):
    gold = [a for a in cat["assets"] if a["layer"] == "gold"]
    assert len(gold) >= 6
    for a in gold:
        assert a["owner"] and a["description"] and a["glossary_terms"] and a["lineage_to_landing"], a["fqn"]


def test_e7_s2_ac2_dominios_glosario_tags(cat):
    assert set(cat["domains"]) == {"Transacciones", "Fraude", "Lending", "Operaciones", "Conciliación"}
    assert {
        "cliente activo",
        "presentación",
        "liquidación",
        "conciliado",
        "monto en riesgo",
        "CFT/APR",
    } <= set(cat["glossary"])
    assets = {a["fqn"]: a for a in cat["assets"]}
    assert "PII" in assets["landing.presentment"]["tags"]
    assert "tokenizado" in assets["bronze.presentments"]["tags"]
    assert "Julian" in cat["owners"]


def test_e7_s2_ac3_carga_openmetadata(pipeline_home, monkeypatch):
    if not _om_up():
        pytest.skip("OpenMetadata (Gilbert) no accesible por el túnel")
    from cardplat.catalog.openmetadata import load

    monkeypatch.setenv("CARDPLAT_HOME", str(pipeline_home.home))
    r = load(OM_URL, "admin@open-metadata.org", os.environ.get("OM_PASSWORD", "admin"))
    assert r["n_errors"] == 0 and r["gold_checks"]
    assert all(all(v for k, v in c.items() if k != "table") for c in r["gold_checks"])


def test_e7_s3_ac1_impacto(cat, pipeline_home):
    r = impact(pipeline_home, "silver.transactions.final_billing_amount_minor")
    flat = {x["fqn"] for xs in r["por_capa"].values() for x in xs}
    assert {"gold.fct_card_spend_daily", "metric.gasto_usd", "dashboard.tablero_negocio"} <= flat
    assert r["owners_a_avisar"]


def test_e7_s3_ac2_columna_inexistente(cat, pipeline_home):
    r = impact(pipeline_home, "silver.transactions.amount_minor")
    assert "error" in r and "silver.transactions.billing_amount_minor" in r["sugerencias"]


def test_e7_s4_ac1_mcp_stdio(cat, pipeline_home):
    msgs = [
        {"jsonrpc": "2.0", "id": 1, "method": "initialize", "params": {}},
        {"jsonrpc": "2.0", "method": "notifications/initialized"},
        {"jsonrpc": "2.0", "id": 2, "method": "tools/list"},
        {
            "jsonrpc": "2.0",
            "id": 3,
            "method": "tools/call",
            "params": {"name": "buscar_activo", "arguments": {"texto": "cliente activo"}},
        },
        {
            "jsonrpc": "2.0",
            "id": 4,
            "method": "tools/call",
            "params": {"name": "impacto_de_cambio", "arguments": {"columna": "silver.cards.status"}},
        },
        {
            "jsonrpc": "2.0",
            "id": 5,
            "method": "tools/call",
            "params": {"name": "definicion_de_metrica", "arguments": {"nombre": "tasa_conciliacion"}},
        },
    ]
    r = subprocess.run(
        [sys.executable, "-m", "cardplat.catalog.mcp_server"],
        input="\n".join(json.dumps(m) for m in msgs),
        capture_output=True,
        text=True,
        cwd=REPO,
        env={**os.environ, "CARDPLAT_HOME": str(pipeline_home.home)},
        timeout=120,
    )
    out = {d["id"]: d for d in map(json.loads, r.stdout.splitlines())}
    assert set(out) == {1, 2, 3, 4, 5}
    assert len(out[2]["result"]["tools"]) == 3
    found = json.loads(out[3]["result"]["content"][0]["text"])
    assert any(a["fqn"] == "gold.dim_customer" for a in found)
    assert json.loads(out[5]["result"]["content"][0]["text"])["sql"]
