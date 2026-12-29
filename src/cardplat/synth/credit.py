"""E2-S5: crédito y cobranza sintéticos. Estados de cuenta, cuotas, pagos, mora por tramos, bloqueo por mora.

Produce eventos (statement_issued, payment_received, credit_line_paused), bloqueos de tarjeta del motor de cobranza
(card_blocked con actor collections-engine) y un archivo diario de posiciones del motor de crédito.
"""

from __future__ import annotations

import random
import uuid
from datetime import date, timedelta

BEHAVIOR = {"full": 0.50, "min": 0.20, "partial": 0.15, "late": 0.10, "none": 0.05}
DPD0 = [(0, 0.86), (12, 0.04), (26, 0.04), (45, 0.03), (75, 0.02), (100, 0.01)]  # mora inicial (días)
MIN_PCT, MIN_FLOOR_USD = 0.05, 10.0


def bucket(dpd: int) -> str:
    if dpd <= 0:
        return "al_dia"
    if dpd <= 30:
        return "1-30"
    if dpd <= 60:
        return "31-60"
    if dpd <= 90:
        return "61-90"
    return "90+"


def _pick(rng, pairs):
    r, acc = rng.random(), 0.0
    for v, w in pairs:
        acc += w
        if r <= acc:
            return v
    return pairs[-1][0]


def simulate(gen) -> tuple[list[dict], list[dict], list[dict]]:
    """Devuelve (eventos de crédito, eventos de ops de cobranza, posiciones diarias)."""
    rng = random.Random(f"{gen.cfg.seed}:credit")
    cfg = gen.cfg
    d0 = date.fromisoformat(cfg.start)
    purchases: dict[tuple[str, str], int] = {}
    for a in gen.auths:
        if a["approved"] and not a["reversed"]:
            k = (a["account_id"], a["day"])
            purchases[k] = purchases.get(k, 0) + a["bill_minor"] + a["incremental_bill"]
    events, ops, positions = [], [], []
    card_by_acc = {c["account_id"]: c for c in gen.cards}
    for acc in gen.accounts:
        prog = next(p for p in gen.programs.values() if p.program_id == acc["program_id"])
        line, ccy = acc["credit_line_minor"], acc["currency"]
        floor = (
            int(MIN_FLOOR_USD * gen.rate(cfg.start, ccy) * (1 if ccy == "CLP" else 100))
            if ccy != "USD"
            else 1000
        )
        behavior = _pick(rng, list(BEHAVIOR.items()))
        dpd0 = _pick(rng, DPD0)
        balance = int(line * rng.uniform(0.05, 0.6))
        if dpd0 > 0:
            due = d0 - timedelta(days=dpd0)
            min_due = max(int(balance * MIN_PCT), floor)
            behavior = "cure" if rng.random() < 0.3 else "none"
        else:
            due = d0 + timedelta(days=rng.randint(1, 25))
            min_due = max(int(balance * MIN_PCT), floor)
        stmt_balance = balance
        paid = 0
        paused = False
        pay_day = _pay_day(rng, behavior, due, d0)
        for i in range(cfg.days):
            day = d0 + timedelta(days=i)
            ds = day.isoformat()
            balance += purchases.get((acc["account_id"], ds), 0)
            if day.day == acc["cycle_day"]:  # cierre de ciclo
                interest = int(stmt_balance * prog.apr_pct / 1200) if paid < stmt_balance else 0
                balance += interest
                min_due = max(int(balance * MIN_PCT), floor)
                due = day + timedelta(days=prog.grace_days)
                stmt_balance, paid = balance, 0
                events.append(
                    {
                        "event_id": _uuid(rng),
                        "event_type": "statement_issued",
                        "event_ts": f"{ds}T03:00:00",
                        "region": "us-east-1",
                        "account_id": acc["account_id"],
                        "statement_id": f"S-{acc['account_id']}-{ds}",
                        "cycle_end": ds,
                        "balance_minor": balance,
                        "minimum_due_minor": min_due,
                        "interest_minor": interest,
                        "due_date": due.isoformat(),
                        "currency": ccy,
                        "schema_version": "v1",
                    }
                )
                if behavior != "cure":
                    pay_day = _pay_day(rng, behavior, due, d0)
            if pay_day == day and balance > 0:
                amount = {
                    "full": stmt_balance,
                    "min": min_due,
                    "partial": int(min_due * rng.uniform(0.3, 0.9)),
                    "late": min_due,
                    "cure": max(min_due, int(balance * 0.3)),
                }.get(behavior, 0)
                amount = min(amount, balance)
                if amount > 0:
                    balance -= amount
                    paid += amount
                    events.append(
                        {
                            "event_id": _uuid(rng),
                            "event_type": "payment_received",
                            "event_ts": f"{ds}T{rng.randint(8, 21):02d}:{rng.randint(0, 59):02d}:00",
                            "region": "us-east-1",
                            "account_id": acc["account_id"],
                            "payment_id": f"PAY-{acc['account_id']}-{ds}",
                            "amount_minor": amount,
                            "currency": ccy,
                            "channel": rng.choice(["app", "transferencia", "efectivo"]),
                            "schema_version": "v1",
                        }
                    )
                    if paid >= min_due:
                        due = day + timedelta(days=60)  # cubrió el mínimo: sin mora hasta el próximo ciclo
                        min_due = 0
                        paused = False
            dpd = max(0, (day - due).days) if min_due > 0 and paid < min_due else 0
            if dpd >= prog.days_to_block and not paused:
                paused = True
                events.append(
                    {
                        "event_id": _uuid(rng),
                        "event_type": "credit_line_paused",
                        "event_ts": f"{ds}T05:00:00",
                        "region": "us-east-1",
                        "account_id": acc["account_id"],
                        "dpd": dpd,
                        "reason": "delinquency",
                        "schema_version": "v1",
                    }
                )
                card = card_by_acc[acc["account_id"]]
                ops.append(
                    {
                        "event_id": _uuid(rng),
                        "event_type": "card_blocked",
                        "event_ts": f"{ds}T05:00:01",
                        "region": "us-east-1",
                        "card_id": card["card_id"],
                        "user_id": card["user_id"],
                        "actor": "collections-engine",
                        "reason": "delinquency",
                        "schema_version": "v1",
                    }
                )
            positions.append(
                {
                    "date": ds,
                    "account_id": acc["account_id"],
                    "program_id": acc["program_id"],
                    "currency": ccy,
                    "credit_line_minor": line,
                    "balance_minor": balance,
                    "available_minor": max(0, line - balance),
                    "minimum_due_minor": min_due,
                    "due_date": due.isoformat(),
                    "dpd": dpd,
                    "dpd_bucket": bucket(dpd),
                    "line_paused": paused,
                }
            )
    return events, ops, positions


def _pay_day(rng, behavior, due: date, d0: date) -> date | None:
    if behavior in ("full", "min", "partial"):
        return due - timedelta(days=rng.randint(0, 3))
    if behavior == "late":
        return due + timedelta(days=rng.randint(5, 15))
    if behavior == "cure":
        return d0 + timedelta(days=rng.randint(0, 6))
    return None


def _uuid(rng) -> str:
    return str(uuid.UUID(int=rng.getrandbits(128), version=4))
