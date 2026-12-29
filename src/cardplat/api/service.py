"""Operations service layer (used by the API and the console). Reads silver/recon; writes the audit trail to
state/ops.db and returns the actions to the pipeline as ops_event (contract v1) in landing."""

from __future__ import annotations

import json
import sqlite3
import uuid
from datetime import UTC, date, datetime, timedelta

import duckdb
import yaml

from cardplat.core.paths import REPO, Paths

VALID_REASONS = {"fraud", "lost", "user_request", "delinquency", "other"}


def _rows(sql: str, params: list | None = None) -> list[dict]:
    rel = duckdb.execute(sql, params or [])
    cols = [d[0] for d in rel.description]
    return [dict(zip(cols, r, strict=True)) for r in rel.fetchall()]


class OpsService:
    def __init__(self, paths: Paths):
        self.paths = paths
        paths.state.mkdir(parents=True, exist_ok=True)
        self.db = sqlite3.connect(paths.state / "ops.db", check_same_thread=False)
        self.db.row_factory = sqlite3.Row
        self.db.executescript("""
        create table if not exists audit (audit_id text primary key, ts text, actor text, action text, card_id text,
            reason text, business_date text, event_id text, detail text);
        create table if not exists card_overrides (card_id text primary key, status text, reason text, actor text,
            ts text);
        create table if not exists cards_api (card_id text primary key, user_id text, card_type text, created_at text,
            created_by text);
        """)

    # ---------------------------------------------------------------- lectura
    def _silver(self, name: str) -> str:
        return f"read_parquet('{self.paths.silver / (name + '.parquet')}')"

    def get_card(self, card_id: str) -> dict | None:
        rows = _rows(
            f"select card_id, user_id, account_id, program_id, card_type, last4, pan_token, status, block_reason,"
            f" cast(issued_date as varchar) issued_date from {self._silver('cards')} where card_id = ?",
            [card_id],
        )
        if not rows:
            r = self.db.execute("select * from cards_api where card_id=?", (card_id,)).fetchone()
            if not r:
                return None
            rows = [
                {
                    "card_id": r["card_id"],
                    "user_id": r["user_id"],
                    "account_id": None,
                    "program_id": None,
                    "card_type": r["card_type"],
                    "last4": None,
                    "pan_token": None,
                    "status": "active",
                    "block_reason": None,
                    "issued_date": r["created_at"][:10],
                }
            ]
        card = rows[0]
        ov = self.db.execute("select * from card_overrides where card_id=?", (card_id,)).fetchone()
        if ov:  # operations action after the last run: the API shows it right away
            card["status"], card["block_reason"] = (
                ov["status"],
                ov["reason"] if ov["status"] == "blocked" else None,
            )
            card["status_source"] = "ops (pendiente de pipeline)"
        else:
            card["status_source"] = "silver"
        return card

    def search(
        self,
        user_id: str | None = None,
        last4: str | None = None,
        card_id: str | None = None,
        limit: int = 50,
    ) -> list[dict]:
        conds, params = [], []
        for col, val in (("user_id", user_id), ("last4", last4), ("card_id", card_id)):
            if val:
                conds.append(f"{col} = ?")
                params.append(val)
        where = " and ".join(conds) or "true"
        rows = _rows(
            f"select card_id, user_id, program_id, card_type, last4, pan_token, status from "
            f"{self._silver('cards')} where {where} order by card_id limit {int(limit)}",
            params,
        )
        return [self.get_card(r["card_id"]) or r for r in rows]

    def transactions(
        self, user_id=None, card_id=None, date_from=None, date_to=None, status=None, page=1, page_size=50
    ) -> dict:
        conds, params = [], []
        if user_id:
            conds.append("c.user_id = ?")
            params.append(user_id)
        if card_id:
            conds.append("t.card_id = ?")
            params.append(card_id)
        if date_from:
            conds.append("t.auth_date >= cast(? as date)")
            params.append(date_from)
        if date_to:
            conds.append("t.auth_date <= cast(? as date)")
            params.append(date_to)
        if status:
            conds.append("t.auth_status = ?")
            params.append(status.upper())
        where = " and ".join(conds) or "true"
        base = (
            f"from {self._silver('transactions')} t join {self._silver('cards')} c using (card_id) "
            f"left join read_parquet('{self.paths.lake / 'recon' / 'recon_transactions.parquet'}') r using (auth_id)"
            f" where {where}"
        )
        total = _rows(f"select count(*) n {base}", params)[0]["n"]
        page, page_size = max(1, int(page)), max(1, min(200, int(page_size)))
        items = _rows(
            f"select t.auth_id, t.card_id, c.user_id, cast(t.auth_ts as varchar) auth_ts, t.merchant_id, t.mcc,"
            f" t.txn_amount_minor, t.txn_currency, t.final_billing_amount_minor billing_amount_minor,"
            f" t.billing_currency, t.installments, t.auth_status status, r.state reconciliation_state "
            f"{base} order by t.auth_ts desc, t.auth_id limit {page_size} offset {(page - 1) * page_size}",
            params,
        )
        return {
            "items": items,
            "page": page,
            "page_size": page_size,
            "total": total,
            "next_page": page + 1 if page * page_size < total else None,
        }

    def reconciliation(self, auth_id: str) -> dict | None:
        R = self.paths.lake / "recon"
        t = _rows(
            f"select * from read_parquet('{R}/recon_transactions.parquet') where auth_id = ?", [auth_id]
        )
        if not t:
            return None
        m = _rows(f"select * from read_parquet('{R}/recon_matches.parquet') where auth_id = ?", [auth_id])
        e = _rows(
            f"select exception_id, type, status, resolution, amount_at_risk_minor, currency, suggested_action, "
            f"proposal_status, detected_on from read_parquet('{R}/recon_exceptions.parquet') where auth_id = ?",
            [auth_id],
        )
        rec = t[0]
        rec["history"] = json.loads(rec["history"])
        return {**rec, "matches": m, "exceptions": e}

    def user_exceptions(self, user_id: str) -> list[dict]:
        R = self.paths.lake / "recon"
        return _rows(
            f"select e.exception_id, e.type, e.status, e.amount_at_risk_usd_minor, e.suggested_action, "
            f"e.proposal_status from read_parquet('{R}/recon_exceptions.parquet') e join "
            f"{self._silver('cards')} c using (card_id) where c.user_id = ? and e.status = 'open'",
            [user_id],
        )

    def program(self, client: str, country: str) -> dict | None:
        p = REPO / "playbooks" / "resolved" / f"{client}_{country.upper()}.yaml"
        return yaml.safe_load(p.read_text()) if p.exists() else None

    # ---------------------------------------------------------------- escritura (auditada)
    def business_date(self) -> str:
        """Next business day the pipeline will process (or the last one of the horizon if everything was processed)."""
        cfg = json.loads((self.paths.landing / "reference" / "synth_config.json").read_text())
        end = date.fromisoformat(cfg["start"]) + timedelta(days=cfg["horizon"] - 1)
        wm_p = self.paths.state / "ingest_watermark.json"
        if not wm_p.exists():
            return cfg["start"]
        last = date.fromisoformat(json.loads(wm_p.read_text())["last_day"])
        return min(last + timedelta(days=1), end).isoformat()

    def set_card_status(self, card_id: str, status: str, reason: str, actor: str) -> dict:
        if status not in ("blocked", "active"):
            raise ValueError("status debe ser blocked o active")
        if not reason or (status == "blocked" and reason not in VALID_REASONS):
            raise ValueError(f"motivo obligatorio; uno de {sorted(VALID_REASONS)}")
        if not actor:
            raise ValueError("actor obligatorio")
        card = self.get_card(card_id)
        if card is None:
            raise KeyError(card_id)
        now = datetime.now(UTC)
        bdate = self.business_date()
        ev = {
            "event_id": str(uuid.uuid4()),
            "event_type": "card_blocked" if status == "blocked" else "card_unblocked",
            "event_ts": f"{bdate}T{now.strftime('%H:%M:%S')}",
            "region": "us-east-1",
            "card_id": card_id,
            "user_id": card["user_id"],
            "actor": actor,
            "reason": reason,
            "schema_version": "v1",
        }
        d = self.paths.landing / "internal" / "events" / f"date={bdate}" / "region=us-east-1"
        d.mkdir(parents=True, exist_ok=True)
        with (d / "console.jsonl").open("a") as f:
            f.write(json.dumps(ev, sort_keys=True) + "\n")
        self.db.execute(
            "insert into audit values (?,?,?,?,?,?,?,?,?)",
            (
                f"AU-{uuid.uuid4().hex[:10]}",
                now.isoformat(),
                actor,
                ev["event_type"],
                card_id,
                reason,
                bdate,
                ev["event_id"],
                json.dumps({"previous_status": card["status"]}),
            ),
        )
        self.db.execute(
            "insert into card_overrides values (?,?,?,?,?) on conflict(card_id) do update set "
            "status=excluded.status, reason=excluded.reason, actor=excluded.actor, ts=excluded.ts",
            (card_id, status, reason, actor, now.isoformat()),
        )
        self.db.commit()
        return {"card": self.get_card(card_id), "event": ev, "business_date": bdate}

    def create_card(self, user_id: str, card_type: str, actor: str) -> dict:
        if card_type not in ("virtual", "physical"):
            raise ValueError("card_type debe ser virtual o physical")
        if not _rows(f"select 1 from {self._silver('users')} where user_id = ?", [user_id]):
            raise KeyError(user_id)
        cid = f"CN{uuid.uuid4().hex[:8].upper()}"
        now = datetime.now(UTC).isoformat()
        self.db.execute("insert into cards_api values (?,?,?,?,?)", (cid, user_id, card_type, now, actor))
        self.db.execute(
            "insert into audit values (?,?,?,?,?,?,?,?,?)",
            (
                f"AU-{uuid.uuid4().hex[:10]}",
                now,
                actor,
                "card_created",
                cid,
                "alta",
                self.business_date(),
                None,
                json.dumps({"card_type": card_type}),
            ),
        )
        self.db.commit()
        return self.get_card(cid)

    def audit(self, card_id: str | None = None) -> list[dict]:
        sql, args = "select * from audit", ()
        if card_id:
            sql, args = sql + " where card_id=?", (card_id,)
        return [dict(r) for r in self.db.execute(sql + " order by ts desc", args).fetchall()]

    def overrides_absorbed(self) -> int:
        """After a run, if silver already shows the override, the override is deleted (the source is silver again)."""
        n = 0
        for r in self.db.execute("select card_id, status from card_overrides").fetchall():
            s = _rows(f"select status from {self._silver('cards')} where card_id = ?", [r["card_id"]])
            if s and s[0]["status"] == r["status"]:
                self.db.execute("delete from card_overrides where card_id=?", (r["card_id"],))
                n += 1
        self.db.commit()
        return n
