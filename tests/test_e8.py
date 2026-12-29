import json
import sqlite3
import subprocess
import sys
from datetime import UTC, datetime, timedelta

import pytest

from cardplat.agents import gateway
from cardplat.agents.day import Atlas
from cardplat.agents.ledger import Ledger
from cardplat.agents.runtime import Agent, live_state, load_cards
from cardplat.core.paths import REPO

T0 = datetime(2026, 12, 1, 12, 0, tzinfo=UTC)


def iso(dt):
    return dt.isoformat()


def test_e8_s1_ac1_tablas_y_estados(tmp_home):
    led = Ledger(tmp_home.state / "agents.db")
    names = {r[0] for r in led.db.execute("select name from sqlite_master where type='table'")}
    assert {
        "agents",
        "tasks",
        "heartbeats",
        "events",
        "costs",
        "verifications",
        "messages",
        "schedule",
        "proposals",
    } <= names
    with pytest.raises(sqlite3.IntegrityError):
        led.db.execute("insert into tasks(task_id, status) values ('x', 'terminado')")


def test_e8_s1_ac2_ciclo_de_tarea(tmp_home):
    led = Ledger(tmp_home.state / "agents.db")
    led.register({"name": "Forja", "role": "ingeniero_datos"})
    tid = led.publish("Atlas", "ingeniero_datos", "ingest", {"day": "d"}, "r1")
    assert led.claim("Forja", "ingeniero_datos")["task_id"] == tid
    led.finish(tid, "done", [{"kind": "file", "ref": "x"}])
    t = led.task(tid)
    assert t["started_at"] and t["finished_at"] and json.loads(t["artifacts"])[0]["ref"] == "x"


def test_e8_s2_ac1_cinco_estados(tmp_home):
    led = Ledger(tmp_home.state / "agents.db")
    now = T0
    # trabajando
    led.db.execute(
        "insert into tasks(task_id, agent, status, started_at, kind) values ('a','A','running',?, 'k')",
        (iso(now - timedelta(seconds=30)),),
    )
    led.heartbeat("A", "trabajando", "a", ts=iso(now - timedelta(seconds=10)))
    # caído: running pero latido viejo
    led.db.execute(
        "insert into tasks(task_id, agent, status, started_at, kind) values ('b','B','running',?, 'k')",
        (iso(now - timedelta(hours=1)),),
    )
    led.heartbeat("B", "trabajando", "b", ts=iso(now - timedelta(minutes=20)))
    # bloqueado
    led.db.execute(
        "insert into tasks(task_id, agent, status, created_at, kind) values ('c','C','pendiente_humano',?,"
        "'k')",
        (iso(now),),
    )
    led.heartbeat("C", "ocioso", ts=iso(now - timedelta(minutes=1)))
    # ocioso
    led.heartbeat("D", "ocioso", ts=iso(now - timedelta(minutes=2)))
    # dormido
    led.heartbeat("E", "ocioso", ts=iso(now - timedelta(hours=3)))
    led.schedule("E", iso(now + timedelta(hours=10)), "corrida diaria")
    got = {a: live_state(led, a, now)["state"] for a in "ABCDE"}
    assert got == {"A": "trabajando", "B": "caído", "C": "bloqueado", "D": "ocioso", "E": "dormido"}


def test_e8_s3_ac1_gateway_fallback_registra_costo(tmp_home, monkeypatch):
    monkeypatch.delenv("ANTHROPIC_API_KEY", raising=False)
    led = Ledger(tmp_home.state / "agents.db")
    out = gateway.complete(led, "Brújula", "t1", "resumen", "hola", fallback=lambda: "texto por reglas")
    assert out["text"] == "texto por reglas" and out["model"] == "rules"
    row = led.db.execute("select model, usd, agent from costs where task_id='t1'").fetchone()
    assert tuple(row) == ("rules", 0.0, "Brújula")


class Rompe(Agent):
    role = "pruebas"

    def handle(self, kind, payload, task_id):
        raise RuntimeError("herramienta caída")


def test_e8_s3_ac2_falla_registrada(tmp_home):
    led = Ledger(tmp_home.state / "agents.db")
    card = {"name": "Prueba", "role": "pruebas"}
    led.register(card)
    tid = led.publish("Atlas", "pruebas", "x", {}, "r")
    Rompe(led, tmp_home, card).step()
    assert led.task(tid)["status"] == "failed"
    ev = led.db.execute("select msg from events where task_id=? and level='error'", (tid,)).fetchall()
    assert ev
    assert live_state(led, "Prueba", datetime.now(UTC))["state"] == "ocioso"


def test_e8_s4_ac1_mensaje_a2a(tmp_home):
    led = Ledger(tmp_home.state / "agents.db")
    for c in load_cards().values():
        led.register(c)
    tid = led.publish("Atlas", "conciliador", "reconcile", {"as_of": "2026-12-01"}, "r")
    m = json.loads(led.db.execute("select payload from messages where task_id=?", (tid,)).fetchone()[0])
    assert (
        m["from"] == "Atlas" and m["to"] == "Balanza" and m["role"] == "conciliador" and m["task_id"] == tid
    )
    assert m["payload"] == {"as_of": "2026-12-01"}


def test_e8_s4_ac2_agent_cards():
    cards = load_cards()
    assert {c["name"] for c in cards.values()} == {
        "Atlas",
        "Aduana",
        "Forja",
        "Lupa",
        "Balanza",
        "Mapa",
        "Brújula",
        "Juez",
    }
    for c in cards.values():
        for k in ("name", "role", "capabilities", "inputs", "outputs", "allowed_tools", "limits"):
            assert c[k], (c["name"], k)


def test_e8_s5_ac1_subagentes_registran():
    files = list((REPO / ".claude/agents").glob("*.md"))
    assert {f.stem for f in files} >= {"forja-builder", "lupa-tester", "juez-verifier"}
    assert all("scripts/ledger.py" in f.read_text() for f in files)


def test_e8_s5_ac2_cli_ledger(tmp_home):
    r = subprocess.run(
        [
            sys.executable,
            str(REPO / "scripts/ledger.py"),
            "--home",
            str(tmp_home.home),
            "log",
            "--agent",
            "lupa-tester",
            "--story",
            "E8-S5",
            "--artifact",
            "file:Makefile",
        ],
        capture_output=True,
        text=True,
    )
    assert r.returncode == 0, r.stderr
    led = Ledger(tmp_home.state / "agents.db")
    t = led.db.execute("select * from tasks where agent='lupa-tester'").fetchone()
    assert t["origin"] == "construccion" and t["status"] == "done"
    assert json.loads(t["artifacts"])[0]["sha256"]


def test_e8_s6_ac1_horizonte_completo(agent_home):
    home, days, results = agent_home
    assert len(days) >= 7 and all(r["verdict"] == "PASS" for r in results), [r["verdict"] for r in results]
    led = Ledger(home.state / "agents.db")
    agents = {r[0] for r in led.db.execute("select distinct agent from tasks")}
    assert {"Atlas", "Aduana", "Forja", "Lupa", "Balanza", "Mapa", "Brújula", "Juez"} <= agents
    assert {r[0] for r in led.db.execute("select day from verifications")} == set(days)
    for d in days:
        assert (home.runs / "days" / d / "resumen.md").exists()


def test_e8_s6_ac2_plata_siempre_pendiente_humano(agent_home):
    import duckdb

    home, _, _ = agent_home
    led = Ledger(home.state / "agents.db")
    open_money = duckdb.sql(
        f"select exception_id from read_parquet('{home.lake}/recon/recon_exceptions.parquet') where status='open' "
        "and proposal_status='pendiente_humano'"
    ).fetchall()
    props = {r[0]: r[1] for r in led.db.execute("select ref, status from proposals where kind='ajuste'")}
    assert open_money and all(props.get(e) == "pendiente_humano" for (e,) in open_money)
    bal = [
        (r[0], json.loads(r[1] or "{}"))
        for r in led.db.execute("select status, result from tasks where agent='Balanza'")
    ]
    with_money = [st for st, res in bal if res.get("propuestas_pendiente_humano", 0) > 0]
    assert with_money and all(st == "pendiente_humano" for st in with_money)
    pid = led.db.execute("select proposal_id from proposals where kind='ajuste' limit 1").fetchone()[0]
    with pytest.raises(PermissionError):
        led.decide(pid, "Balanza", approve=True)


def test_e8_s6_ac3_replanifica_y_escala(agent_home, monkeypatch):
    home, days, _ = agent_home
    from cardplat.agents import team

    def siempre_fail(self, kind, payload, task_id):
        p = self.paths.runs / "days" / payload["day"] / f"juez_intento{payload['attempt']}.md"
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text("FAIL provocado")
        self.ledger.verification(payload["run_id"], payload["day"], "FAIL", str(p), payload["attempt"], {})
        from cardplat.agents.runtime import file_artifact

        return [file_artifact(p, self.paths.home)], {"verdict": "FAIL"}

    monkeypatch.setattr(team.Juez, "handle", siempre_fail)
    led = Ledger(home.state / "agents.db")
    r = Atlas(led, home).run_day(days[-1])
    assert r["verdict"] == "FAIL" and len(r["attempts"]) == 3
    root = led.db.execute(
        "select status from tasks where agent='Atlas' order by created_at desc limit 1"
    ).fetchone()
    assert root[0] == "pendiente_humano"
    assert led.db.execute("select count(*) from proposals where kind='escalamiento'").fetchone()[0] >= 1
