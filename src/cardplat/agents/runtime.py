"""Lightweight agent runtime (E8-S2/S3/S4). No framework: each agent is a class with `handle(kind, payload)`.

The deterministic parts (ingest, dbt, reconciliation, verification) are TOOLS; the agent decides the order,
classifies and writes. Everything goes through the ledger: heartbeats, events, costs, artifacts.
"""

from __future__ import annotations

import hashlib
import json
import time
from datetime import datetime, timedelta
from pathlib import Path

from cardplat.agents.ledger import Ledger
from cardplat.core.paths import REPO, Paths

CARDS = Path(__file__).parent / "cards"
WORKING_S, SLEEP_S = 60, 300


def load_cards() -> dict[str, dict]:
    return {c["role"]: c for c in (json.loads(p.read_text()) for p in sorted(CARDS.glob("*.json")))}


# ---------------------------------------------------------------------- E8-S2 estado vivo
def live_state(ledger: Ledger, agent: str, now: datetime) -> dict:
    """trabajando: heartbeat < 60 s with a running task · ocioso: heartbeat < 5 min, no running task · dormido: no
    heartbeat for > 5 min, with a future schedule · bloqueado: a task in blocked/pendiente_humano · caído: a running
    task whose last heartbeat is 60 s old or more."""
    db = ledger.db
    hb = db.execute(
        "select ts, state, task_id from heartbeats where agent=? order by ts desc limit 1", (agent,)
    ).fetchone()
    running = db.execute(
        "select task_id, kind, started_at from tasks where agent=? and status='running' "
        "order by started_at desc limit 1",
        (agent,),
    ).fetchone()
    blocked = db.execute(
        "select task_id, kind from tasks where agent=? and status in ('blocked','pendiente_humano') "
        "order by created_at desc limit 1",
        (agent,),
    ).fetchone()
    sched = db.execute("select next_run_at, what from schedule where agent=?", (agent,)).fetchone()
    age = (now - datetime.fromisoformat(hb["ts"])).total_seconds() if hb else None
    if running and age is not None and age < WORKING_S:
        state, task = "trabajando", running["kind"]
    elif running and (age is None or age >= WORKING_S):
        state, task = "caído", running["kind"]
    elif blocked:
        state, task = "bloqueado", blocked["kind"]
    elif age is not None and age < SLEEP_S:
        state, task = "ocioso", None
    elif sched and datetime.fromisoformat(sched["next_run_at"]) > now:
        state, task = "dormido", sched["what"]
    else:
        state, task = "dormido" if sched else "ocioso", None
    return {
        "agent": agent,
        "state": state,
        "task": task,
        "last_heartbeat": hb["ts"] if hb else None,
        "heartbeat_age_s": round(age, 1) if age is not None else None,
        "next_run_at": sched["next_run_at"] if sched else None,
    }


# ---------------------------------------------------------------------- artefactos verificables
def file_artifact(path: Path, home: Path) -> dict:
    try:
        ref = str(path.relative_to(home))
    except ValueError:
        ref = str(path.relative_to(REPO))
    return {"kind": "file", "ref": ref, "sha256": hashlib.sha256(path.read_bytes()).hexdigest()}


def rows_artifact(path: Path, home: Path, min_rows: int = 1) -> dict:
    return {"kind": "rows", "ref": str(path.relative_to(home)), "min_rows": min_rows}


class NeedsHuman(Exception):
    """The agent finished its part, but the result needs a human decision."""

    def __init__(self, msg: str, artifacts: list | None = None, result: dict | None = None):
        super().__init__(msg)
        self.artifacts, self.result = artifacts or [], result or {}


class Agent:
    role = ""

    def __init__(self, ledger: Ledger, paths: Paths, card: dict):
        self.ledger, self.paths, self.card = ledger, paths, card
        self.name = card["name"]

    def handle(self, kind: str, payload: dict, task_id: str) -> tuple[list, dict]:
        raise NotImplementedError

    def step(self) -> str | None:
        """Takes a task of its role from the ledger, runs it and records the result."""
        t = self.ledger.claim(self.name, self.role)
        if t is None:
            self.ledger.heartbeat(self.name, "ocioso")
            return None
        tid = t["task_id"]
        self.ledger.heartbeat(self.name, "trabajando", tid)
        self.ledger.event(self.name, f"{t['kind']}.start", tid)
        t0 = time.perf_counter()
        try:
            artifacts, result = self.handle(t["kind"], json.loads(t["payload"] or "{}"), tid)
            status = "done"
        except NeedsHuman as h:
            artifacts, result, status = h.artifacts, {**h.result, "motivo": str(h)}, "pendiente_humano"
        except Exception as e:  # noqa: BLE001 — the failure is recorded; Atlas decides
            artifacts, result, status = [], {"error": repr(e)}, "failed"
            self.ledger.event(self.name, f"{t['kind']}.error", tid, level="error", error=repr(e))
        secs = time.perf_counter() - t0
        self.ledger.cost(tid, self.name, "compute", 0, 0, 0.0, round(secs, 3), 0)
        self.ledger.finish(tid, status, artifacts, result)
        self.ledger.heartbeat(self.name, "ocioso")
        self.ledger.event(self.name, f"{t['kind']}.{status}", tid, seconds=round(secs, 3))
        return tid


def next_day_9am(day: str) -> str:
    return (datetime.fromisoformat(day) + timedelta(days=1, hours=9)).isoformat() + "+00:00"
