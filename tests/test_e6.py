import shutil

import httpx
import pytest
from fastapi.testclient import TestClient

from cardplat.api.app import create_app
from cardplat.api.auth import create_client
from cardplat.api.receiver import create_receiver
from cardplat.api.service import OpsService
from cardplat.api.webhooks import WebhookSender, events_for_day, sign
from cardplat.core.paths import REPO, get_paths
from cardplat.synth.pan import find_pans


@pytest.fixture
def api(pipeline_home):
    secret = create_client(pipeline_home.state, "quickbite-test")
    c = TestClient(create_app(str(pipeline_home.home)))
    tok = c.post(
        "/oauth/token",
        data={"grant_type": "client_credentials", "client_id": "quickbite-test", "client_secret": secret},
    ).json()["access_token"]
    c.headers["Authorization"] = f"Bearer {tok}"
    return c, pipeline_home


@pytest.fixture
def home_copy(pipeline_home, tmp_path):
    dst = tmp_path / "h"
    shutil.copytree(pipeline_home.home, dst, ignore=shutil.ignore_patterns("*.duckdb", "dbt_logs"))
    return get_paths(dst)


def test_e6_s1_ac1_contrato_api(api):
    c, home = api
    anon = TestClient(c.app)
    assert anon.get("/cards/C000001").status_code == 401
    assert (
        anon.post(
            "/oauth/token",
            data={"grant_type": "client_credentials", "client_id": "quickbite-test", "client_secret": "mala"},
        ).status_code
        == 401
    )
    r = c.get("/cards/C000001")
    assert r.status_code == 200 and set(r.json()) >= {"card_id", "status", "last4", "pan_token"}
    assert c.get("/cards/NOEXISTE").status_code == 404
    assert (
        c.patch("/cards/C000001", json={"status": "blocked", "reason": "", "actor": "x"}).status_code == 422
    )
    new = c.post("/cards", json={"user_id": "U000002", "card_type": "virtual"})
    assert new.status_code == 201 and new.json()["status"] == "active"
    assert c.get("/programs/QuickBite/AR").json()["billing_currency"] == "ARS"
    tx = c.get("/transactions", params={"user_id": "U000001"}).json()["items"]
    if tx:
        rec = c.get(f"/transactions/{tx[0]['auth_id']}/reconciliation")
        assert rec.status_code == 200 and "history" in rec.json()
    assert c.get("/transactions").status_code == 400


def test_e6_s1_ac2_paginacion(api):
    c, home = api
    import duckdb

    uid = duckdb.sql(
        f"select c.user_id from read_parquet('{home.silver}/transactions.parquet') t join "
        f"read_parquet('{home.silver}/cards.parquet') c using (card_id) group by 1 order by count(*) desc "
        "limit 1"
    ).fetchall()[0][0]
    p1 = c.get("/transactions", params={"user_id": uid, "page_size": 2}).json()
    assert p1["total"] >= 3 and p1["next_page"] == 2 and len(p1["items"]) == 2
    p2 = c.get("/transactions", params={"user_id": uid, "page_size": 2, "page": 2}).json()
    assert not ({i["auth_id"] for i in p1["items"]} & {i["auth_id"] for i in p2["items"]})
    last = (p1["total"] + 1) // 2
    assert (
        c.get("/transactions", params={"user_id": uid, "page_size": 2, "page": last}).json()["next_page"]
        is None
    )


def test_e6_s1_ac3_openapi(api):
    c, _ = api
    paths = set(c.get("/openapi.json").json()["paths"])
    assert {
        "/cards",
        "/cards/{card_id}",
        "/transactions",
        "/transactions/{auth_id}/reconciliation",
        "/programs/{client}/{country}",
        "/oauth/token",
    } <= paths
    assert (REPO / "docs/openapi.json").exists()


def test_e6_s2_ac1_firma(home_copy):
    good = TestClient(create_receiver("s3cr3t"))
    s = WebhookSender(home_copy, "http://testserver/hooks", "s3cr3t", client=good, sleep=lambda _: None)
    ev = events_for_day(home_copy, "2026-12-02")[:3]
    assert ev and s.send_all(ev) == {"sent": 3, "failed": 0}
    assert good.get("/received").json()["n"] == 3
    bad = TestClient(create_receiver("otra"))
    body = b'{"id":"x"}'
    assert (
        bad.post("/hooks", content=body, headers={"X-Cardplat-Signature": sign("s3cr3t", body)}).status_code
        == 401
    )


def test_e6_s2_ac2_reintentos_backoff(home_copy):
    calls, sleeps = [], []

    def handler(request):
        calls.append(1)
        return httpx.Response(500 if len(calls) <= 2 else 200)

    s = WebhookSender(
        home_copy,
        "http://hooks.local/x",
        "k",
        client=httpx.Client(transport=httpx.MockTransport(handler)),
        sleep=sleeps.append,
        base_delay=0.5,
    )
    ev = {"id": "evt_test_1", "type": "transaction.processed", "data": {}}
    assert s.send(ev) and len(calls) == 3 and sleeps == [0.5, 1.0]
    rows = s.db.execute(
        "select attempt, ok from deliveries where event_id='evt_test_1' order by attempt"
    ).fetchall()
    assert rows == [(1, 0), (2, 0), (3, 1)]
    assert s.send(ev) and len(calls) == 3


def test_e6_s3_ac1_bloqueo_llega_al_lake(home_copy):
    from cardplat.ingest.bronze import Ingestor
    from cardplat.transform import build

    svc = OpsService(home_copy)
    cid = "C000003"
    assert svc.get_card(cid)["status"] == "active"
    r = svc.set_card_status(cid, "blocked", "lost", "operador.prueba")
    c = svc.get_card(cid)
    assert c["status"] == "blocked" and c["status_source"].startswith("ops")
    Ingestor(home_copy, "console-test").day(r["business_date"])
    assert build(home_copy, "silver")["success"]
    assert OpsService(home_copy).overrides_absorbed() == 1
    c2 = OpsService(home_copy).get_card(cid)
    assert c2["status"] == "blocked" and c2["status_source"] == "silver" and c2["block_reason"] == "lost"


def test_e6_s3_ac2_motivo_y_operador(home_copy):
    svc = OpsService(home_copy)
    with pytest.raises(ValueError):
        svc.set_card_status("C000004", "blocked", "", "op")
    with pytest.raises(ValueError):
        svc.set_card_status("C000004", "blocked", "fraud", "")
    svc.set_card_status("C000004", "blocked", "fraud", "op.1")
    a = svc.audit("C000004")
    assert a and a[0]["actor"] == "op.1" and a[0]["reason"] == "fraud" and a[0]["action"] == "card_blocked"


def test_e6_s3_ac3_consola_renderiza_sin_pan(home_copy, monkeypatch):
    from streamlit.testing.v1 import AppTest

    monkeypatch.setenv("CARDPLAT_HOME", str(home_copy.home))
    at = AppTest.from_file(str(REPO / "apps/console/app.py"), default_timeout=120)
    at.query_params["user_id"] = "U000001"
    at.run()
    assert not at.exception
    text = " ".join(str(df.value.to_csv()) for df in at.dataframe) + " ".join(m.value for m in at.markdown)
    assert at.dataframe and not find_pans(text)
