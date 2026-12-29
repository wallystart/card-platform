"""Ledger de agentes (SQLite, state/agents.db): registro A2A-lite, tareas, latidos, eventos, costos, verificaciones.

Los agentes no se llaman entre sí: publican y toman tareas de acá; se descubren por su Agent Card.
"""

from __future__ import annotations

import json
import sqlite3
import uuid
from datetime import UTC, datetime
from pathlib import Path

SCHEMA = """
create table if not exists agents (name text primary key, role text, card text, registered_at text);
create table if not exists tasks (
    task_id text primary key, agent text, role text, run_id text, story text, kind text,
    status text check (status in ('queued','running','done','failed','blocked','pendiente_humano')),
    payload text, created_at text, started_at text, finished_at text, artifacts text, result text,
    parent_task text, attempt integer default 1, origin text default 'operacion');
create table if not exists heartbeats (agent text, ts text, state text, task_id text);
create table if not exists events (ts text, agent text, task_id text, level text, msg text, data text);
create table if not exists costs (ts text, task_id text, agent text, model text, tokens_in integer,
    tokens_out integer, usd real, compute_s real, latency_ms integer);
create table if not exists verifications (ts text, run_id text, day text, verdict text, report text,
    attempt integer, checks text);
create table if not exists messages (msg_id text primary key, ts text, sender text, to_agent text, to_role text,
    task_id text, payload text);
create table if not exists schedule (agent text primary key, next_run_at text, what text);
create table if not exists proposals (proposal_id text primary key, created_at text, agent text, task_id text,
    kind text, ref text, amount_usd_minor integer, summary text, status text, decided_by text, decided_at text);
create index if not exists ix_tasks_role on tasks(role, status);
create index if not exists ix_hb on heartbeats(agent, ts);
"""


def now_iso() -> str:
    return datetime.now(UTC).isoformat(timespec="milliseconds")


class Ledger:
    def __init__(self, path: Path):
        path.parent.mkdir(parents=True, exist_ok=True)
        self.path = path
        self.db = sqlite3.connect(path, timeout=30)
        self.db.row_factory = sqlite3.Row
        self.db.executescript(SCHEMA)

    def close(self):
        self.db.commit()
        self.db.close()

    def _x(self, sql, args=()):
        cur = self.db.execute(sql, args)
        self.db.commit()
        return cur

    # registro
    def register(self, card: dict) -> None:
        self._x(
            "insert into agents values (?,?,?,?) on conflict(name) do update set card=excluded.card, "
            "role=excluded.role",
            (card["name"], card["role"], json.dumps(card, ensure_ascii=False), now_iso()),
        )

    def discover(self, role: str) -> dict | None:
        r = self.db.execute("select card from agents where role=?", (role,)).fetchone()
        return json.loads(r["card"]) if r else None

    # tareas y mensajes (A2A-lite)
    def publish(
        self,
        sender: str,
        role: str,
        kind: str,
        payload: dict,
        run_id: str,
        story: str = "",
        parent: str | None = None,
        attempt: int = 1,
        origin: str = "operacion",
    ) -> str:
        tid = f"T-{uuid.uuid4().hex[:12]}"
        target = self.discover(role)
        agent = target["name"] if target else None
        ts = now_iso()
        self._x(
            "insert into tasks(task_id, agent, role, run_id, story, kind, status, payload, created_at, "
            "parent_task, attempt, origin) values (?,?,?,?,?,?,?,?,?,?,?,?)",
            (
                tid,
                agent,
                role,
                run_id,
                story,
                kind,
                "queued",
                json.dumps(payload, ensure_ascii=False),
                ts,
                parent,
                attempt,
                origin,
            ),
        )
        self._x(
            "insert into messages values (?,?,?,?,?,?,?)",
            (
                f"M-{uuid.uuid4().hex[:12]}",
                ts,
                sender,
                agent,
                role,
                tid,
                json.dumps(
                    {
                        "from": sender,
                        "to": agent,
                        "role": role,
                        "task_id": tid,
                        "kind": kind,
                        "payload": payload,
                    },
                    ensure_ascii=False,
                ),
            ),
        )
        return tid

    def claim(self, agent: str, role: str) -> sqlite3.Row | None:
        r = self.db.execute(
            "select * from tasks where role=? and status='queued' order by created_at limit 1", (role,)
        ).fetchone()
        if r:
            self._x(
                "update tasks set status='running', agent=?, started_at=? where task_id=?",
                (agent, now_iso(), r["task_id"]),
            )
        return r

    def finish(self, task_id: str, status: str, artifacts: list | None = None, result: dict | None = None):
        self._x(
            "update tasks set status=?, finished_at=?, artifacts=?, result=? where task_id=?",
            (
                status,
                now_iso(),
                json.dumps(artifacts or [], ensure_ascii=False),
                json.dumps(result or {}, ensure_ascii=False, default=str),
                task_id,
            ),
        )

    def task(self, task_id: str) -> sqlite3.Row:
        return self.db.execute("select * from tasks where task_id=?", (task_id,)).fetchone()

    def heartbeat(self, agent: str, state: str, task_id: str | None = None, ts: str | None = None):
        self._x("insert into heartbeats values (?,?,?,?)", (agent, ts or now_iso(), state, task_id))

    def event(self, agent: str, msg: str, task_id: str | None = None, level: str = "info", **data):
        self._x(
            "insert into events values (?,?,?,?,?,?)",
            (now_iso(), agent, task_id, level, msg, json.dumps(data, ensure_ascii=False, default=str)),
        )

    def cost(self, task_id, agent, model, tokens_in, tokens_out, usd, compute_s=0.0, latency_ms=0):
        self._x(
            "insert into costs values (?,?,?,?,?,?,?,?,?)",
            (now_iso(), task_id, agent, model, tokens_in, tokens_out, usd, compute_s, latency_ms),
        )

    def verification(self, run_id, day, verdict, report, attempt, checks):
        self._x(
            "insert into verifications values (?,?,?,?,?,?,?)",
            (now_iso(), run_id, day, verdict, report, attempt, json.dumps(checks, ensure_ascii=False)),
        )

    def schedule(self, agent: str, next_run_at: str, what: str):
        self._x(
            "insert into schedule values (?,?,?) on conflict(agent) do update set next_run_at=excluded.next_run_at,"
            " what=excluded.what",
            (agent, next_run_at, what),
        )

    # propuestas que requieren humano (regla dura 5)
    def propose(self, agent, task_id, kind, ref, amount_usd_minor, summary) -> str:
        pid = f"P-{kind[:4]}-{ref}"
        self._x(
            "insert into proposals values (?,?,?,?,?,?,?,?,?,?,?) on conflict(proposal_id) do update set "
            "summary=excluded.summary, amount_usd_minor=excluded.amount_usd_minor",
            (
                pid,
                now_iso(),
                agent,
                task_id,
                kind,
                ref,
                amount_usd_minor,
                summary,
                "pendiente_humano",
                None,
                None,
            ),
        )
        return pid

    def decide(self, proposal_id: str, decided_by: str, approve: bool) -> None:
        if not decided_by or decided_by.lower() in {
            "atlas",
            "aduana",
            "forja",
            "lupa",
            "balanza",
            "mapa",
            "brújula",
            "brujula",
            "juez",
        }:
            raise PermissionError("solo un humano decide propuestas de plata")
        self._x(
            "update proposals set status=?, decided_by=?, decided_at=? where proposal_id=? "
            "and status='pendiente_humano'",
            ("aprobada" if approve else "rechazada", decided_by, now_iso(), proposal_id),
        )
