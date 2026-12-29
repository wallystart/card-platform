"""Outgoing webhooks (E6-S2): transaction.processed, transaction.reversed, credit_line.paused.
HMAC-SHA256 signature (header X-Cardplat-Signature), retries with exponential backoff and a delivery log."""

from __future__ import annotations

import hashlib
import hmac
import json
import sqlite3
import time
from collections.abc import Callable
from datetime import UTC, datetime

import duckdb
import httpx

from cardplat.core.paths import Paths

MAX_ATTEMPTS = 5


def sign(secret: str, body: bytes) -> str:
    return "sha256=" + hmac.new(secret.encode(), body, hashlib.sha256).hexdigest()


def events_for_day(paths: Paths, day: str) -> list[dict]:
    S = paths.silver
    out = []
    for r in duckdb.execute(
        f"select auth_id, card_id, final_billing_amount_minor, billing_currency, auth_status "
        f"from read_parquet('{S}/transactions.parquet') where auth_date = cast(? as date) "
        f"and auth_status in ('APPROVED','REVERSED') order by auth_id",
        [day],
    ).fetchall():
        out.append(
            {
                "id": f"evt_{r[0]}_processed",
                "type": "transaction.processed",
                "data": {"transaction_id": r[0], "card_id": r[1], "amount_minor": r[2], "currency": r[3]},
            }
        )
        if r[4] == "REVERSED":
            out.append(
                {
                    "id": f"evt_{r[0]}_reversed",
                    "type": "transaction.reversed",
                    "data": {"transaction_id": r[0], "card_id": r[1], "amount_minor": r[2], "currency": r[3]},
                }
            )
    for r in duckdb.execute(
        f"select event_id, account_id, dpd from read_parquet('{S}/credit_line_pauses.parquet') "
        f"where cast(paused_at as date) = cast(? as date) order by event_id",
        [day],
    ).fetchall():
        out.append(
            {
                "id": f"evt_{r[0]}",
                "type": "credit_line.paused",
                "data": {"account_id": r[1], "days_past_due": r[2], "reason": "delinquency"},
            }
        )
    return out


class WebhookSender:
    def __init__(
        self,
        paths: Paths,
        url: str,
        secret: str,
        client: httpx.Client | None = None,
        sleep: Callable[[float], None] = time.sleep,
        base_delay: float = 0.5,
    ):
        self.url, self.secret, self.sleep, self.base_delay = url, secret, sleep, base_delay
        self.client = client or httpx.Client(timeout=5)
        paths.state.mkdir(parents=True, exist_ok=True)
        self.db = sqlite3.connect(paths.state / "webhooks.db")
        self.db.execute(
            "create table if not exists deliveries (event_id text, type text, attempt integer, ts text, "
            "status_code integer, ok integer, error text)"
        )
        self.db.execute("create table if not exists delivered (event_id text primary key, ts text)")

    def already(self, event_id: str) -> bool:
        return self.db.execute("select 1 from delivered where event_id=?", (event_id,)).fetchone() is not None

    def send(self, event: dict) -> bool:
        if self.already(event["id"]):
            return True  # idempotent: what was delivered is not sent again
        body = json.dumps({**event, "created": datetime.now(UTC).isoformat()}, sort_keys=True).encode()
        headers = {
            "Content-Type": "application/json",
            "X-Cardplat-Signature": sign(self.secret, body),
            "X-Cardplat-Event-Id": event["id"],
        }
        for attempt in range(1, MAX_ATTEMPTS + 1):
            code, err = None, None
            try:
                r = self.client.post(self.url, content=body, headers=headers)
                code = r.status_code
                ok = 200 <= code < 300
            except httpx.HTTPError as e:
                ok, err = False, repr(e)
            self.db.execute(
                "insert into deliveries values (?,?,?,?,?,?,?)",
                (event["id"], event["type"], attempt, datetime.now(UTC).isoformat(), code, int(ok), err),
            )
            self.db.commit()
            if ok:
                self.db.execute(
                    "insert or ignore into delivered values (?,?)",
                    (event["id"], datetime.now(UTC).isoformat()),
                )
                self.db.commit()
                return True
            if attempt < MAX_ATTEMPTS:
                self.sleep(self.base_delay * 2 ** (attempt - 1))  # backoff exponencial
        return False

    def send_all(self, events: list[dict]) -> dict:
        res = {"sent": 0, "failed": 0}
        for e in events:
            res["sent" if self.send(e) else "failed"] += 1
        return res
