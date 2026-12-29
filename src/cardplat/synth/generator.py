"""Synthetic data generator with ground truth (E2).

Everything comes from a seed: same parameters → same files, byte for byte.
Output zones (as if they arrived from outside):
  lake/landing/internal/   authorizer and console events (JSONL per day and region)
  lake/landing/network/    network-style files (CSV): card issuance (with test PANs), presentments,
                           net settlement per currency. The ONLY zone with PANs.
  lake/landing/usdc/       simulated on-chain ledger of USDC settlement (JSONL per block day)
  lake/landing/reference/  synthetic FX and inflation, resolved programs
  lake/_truth/             injected anomalies (the conciliator does NOT read this folder)
"""

from __future__ import annotations

import csv
import hashlib
import io
import json
import math
import random
import uuid
from dataclasses import dataclass, field
from datetime import date, datetime, timedelta
from pathlib import Path

import pyarrow as pa
import pyarrow.parquet as pq

from cardplat.core.money import convert_minor, to_minor, usd_cents_to_usdc_units
from cardplat.playbooks.models import load_clients, load_markets
from cardplat.playbooks.resolver import resolve_all
from cardplat.playbooks.scenarios import fx_and_inflation, load_scenario
from cardplat.synth.pan import make_pan

REGIONS = ("us-east-1", "us-west-2")
COUNTRY_MIX = {"AR": 0.30, "MX": 0.25, "BR": 0.20, "CO": 0.15, "CL": 0.05, "PE": 0.05}
MCCS = {  # mcc: (description, USD median, allows tips)
    "5814": ("delivery / comida rápida", 14.0, True),
    "5812": ("restaurantes", 28.0, True),
    "4121": ("viajes / remis", 9.0, True),
    "5411": ("supermercados", 35.0, False),
    "5541": ("combustible", 30.0, False),
    "5999": ("comercio minorista", 22.0, False),
    "4899": ("streaming (exterior)", 10.0, False),
}
TIP_MCCS = {k for k, v in MCCS.items() if v[2]}
NORMAL_LAG = [(0, 0.30), (1, 0.45), (2, 0.18), (3, 0.07)]
LATE_LAG = (5, 8)
EXPIRY_DAYS = 4  # no presentment after N days → exception (the conciliator uses it too)
TAIL_DAYS = 12  # extra days of network/USDC files after the last authorization day
MISSING_REF_RATE = 0.05  # normal presentments without a reference: they force heuristic matching

ANOMALY_TYPES = [
    "missing_presentment",
    "orphan_presentment",
    "amount_mismatch_tip",
    "amount_mismatch_fx",
    "duplicate_presentment",
    "late_presentment",
    "reversal_without_auth",
    "settlement_short",
    "usdc_missing",
    "usdc_amount_diff",
    "cross_region_duplicate_event",
    "schema_drift",
]
DEFAULT_RATES = {
    "missing_presentment": 0.005,
    "orphan_presentment": 0.003,
    "amount_mismatch_tip": 0.02,
    "amount_mismatch_fx": 0.03,
    "duplicate_presentment": 0.003,
    "late_presentment": 0.005,
    "reversal_without_auth": 0.03,
    "settlement_short": 0.06,
    "usdc_missing": 0.10,
    "usdc_amount_diff": 0.10,
    "cross_region_duplicate_event": 0.004,
    "schema_drift": 0.25,
}
MIN_PER_TYPE = 2  # guarantees that each type appears even at a small scale (to measure recall)

# Ambiguous cases (E2-S8): the data alone does not say which authorization a presentment belongs to, or the
# difference sits on the edge of the FX tolerance. The truth keeps the real answer in `detail`.
AMBIGUOUS_TYPES = [
    "ambiguous_twin_purchase",  # two identical purchases (card, merchant, amount, day), presented without reference
    "ambiguous_partial_presentments",  # one authorization, two partial presentments that add up to it
    "ambiguous_multi_candidate",  # a presentment without reference that fits two authorizations
    "fx_tolerance_edge",  # the network's own FX rate leaves the difference at the tolerance (+1) or just past it (+2)
    "late_out_of_window",  # a presentment without reference that arrives after the heuristic matching window
]
# Not an anomaly of the network: a real timing case that the conciliator has to wait for (E5-S7)
TIMING_TYPES = ["incremental_after_midnight"]
AMBIGUOUS_RATES = {
    "ambiguous_twin_purchase": 0.002,
    "ambiguous_partial_presentments": 0.002,
    "ambiguous_multi_candidate": 0.002,
    "fx_tolerance_edge": 0.01,
    "late_out_of_window": 0.002,
}
FX_EDGE_TOLERANCE_MINOR = 1  # the conciliator's FX tolerance (policy); the edge cases land at +1 and +2
MATCH_WINDOW_DAYS = 10  # the conciliator's heuristic window; late_out_of_window lands at 11-12 days


@dataclass
class SynthConfig:
    seed: int = 42
    start: str = "2026-12-01"
    days: int = 7
    users: int = 2000
    scenario: str = "base"
    auths_per_user_day: float = 0.6
    rates: dict = field(default_factory=lambda: {**DEFAULT_RATES, **AMBIGUOUS_RATES})
    drift_from_day: int = 2  # day from which an ops_events producer publishes contract v2 (breaking)
    wallet_v2_from_day: int = (
        3  # day from which auth_request is v2, backward compatible (optional wallet_type)
    )

    @property
    def horizon(self) -> int:
        return self.days + TAIL_DAYS


def _d(start: str, i: int) -> str:
    return (date.fromisoformat(start) + timedelta(days=i)).isoformat()


def _uuid(rng: random.Random) -> str:
    return str(uuid.UUID(int=rng.getrandbits(128), version=4))


def _ref(rng: random.Random) -> str:
    return "".join(rng.choice("ABCDEFGHJKLMNPQRSTUVWXYZ23456789") for _ in range(8))


def _pick(rng: random.Random, weights: dict):
    r, acc = rng.random(), 0.0
    for k, w in weights.items():
        acc += w
        if r <= acc:
            return k
    return k


class Generator:
    def __init__(self, cfg: SynthConfig):
        self.cfg = cfg
        self.markets = load_markets()
        self.client = load_clients()["QuickBite"]
        self.programs = {c: r.config for c, r in resolve_all(self.client, self.markets).items()}
        self.sc = load_scenario(cfg.scenario)
        fx_rows, infl_rows = fx_and_inflation(self.markets, self.sc, cfg.start, cfg.horizon, cfg.seed)
        self.fx_rows, self.infl_rows = fx_rows, infl_rows
        self.fx = {(r["date"], r["currency"]): r["official_rate"] for r in fx_rows}
        self.truth: list[dict] = []
        self.counts: dict[str, int] = {}

    def rng(self, name: str) -> random.Random:
        return random.Random(f"{self.cfg.seed}:{name}")

    def rate(self, day: str, ccy: str) -> float:
        return self.fx[(day, ccy)]

    def _truth(
        self,
        typ: str,
        entity_type: str,
        entity_id: str,
        day: str,
        amount_minor: int = 0,
        currency: str = "",
        detail: dict | None = None,
    ) -> None:
        self.truth.append(
            {
                "anomaly_id": f"A{len(self.truth) + 1:06d}",
                "type": typ,
                "entity_type": entity_type,
                "entity_id": entity_id,
                "day": day,
                "amount_minor": int(amount_minor),
                "currency": currency,
                "detail": json.dumps(detail, sort_keys=True) if detail else "",
            }
        )

    def _select(self, rng: random.Random, items: list, typ: str) -> set:
        """Picks which items get the anomaly `typ`: configurable rate with a guaranteed minimum."""
        if not items:
            return set()
        k = max(MIN_PER_TYPE, math.ceil(len(items) * self.cfg.rates.get(typ, 0)))
        if self.cfg.rates.get(typ, 0) == 0:
            k = 0
        return set(rng.sample(range(len(items)), min(k, len(items))))

    # ------------------------------------------------------------------ E2-S1 entidades
    def entities(self) -> None:
        rng = self.rng("entities")
        start = self.cfg.start
        self.merchants = []
        mid = 0
        for country, mk in sorted(self.markets.items()):
            if country == "GLOBAL":
                continue
            ccy = mk.currency
            self.merchants.append(
                {
                    "merchant_id": f"M{mid:05d}",
                    "name": f"QuickBite {country}",
                    "mcc": "5814",
                    "country": country,
                    "currency": ccy,
                    "acquirer_id": f"ACQ-{country}-1",
                    "is_client": True,
                }
            )
            mid += 1
            for i in range(24):
                mcc = rng.choice([m for m in MCCS if m != "4899"])
                self.merchants.append(
                    {
                        "merchant_id": f"M{mid:05d}",
                        "name": f"Comercio {country}-{i:02d}",
                        "mcc": mcc,
                        "country": country,
                        "currency": ccy,
                        "acquirer_id": f"ACQ-{country}-{1 + i % 3}",
                        "is_client": False,
                    }
                )
                mid += 1
        for i in range(4):  # foreign merchants in USD (cross-border purchases)
            self.merchants.append(
                {
                    "merchant_id": f"M{mid:05d}",
                    "name": f"Streaming Global {i}",
                    "mcc": "4899",
                    "country": "US",
                    "currency": "USD",
                    "acquirer_id": "ACQ-US-1",
                    "is_client": False,
                }
            )
            mid += 1
        self.by_country = {}
        for m in self.merchants:
            self.by_country.setdefault(m["country"], []).append(m)

        self.users, self.accounts, self.cards, self.pans = [], [], [], {}
        used_pans: set[str] = set()
        for i in range(self.cfg.users):
            country = _pick(rng, COUNTRY_MIX)
            prog = self.programs[country]
            score = max(560, min(840, int(rng.gauss(690, 55))))
            kyc = max(prog.kyc_level, rng.choice([prog.kyc_level, prog.kyc_level, 3]))
            uid = f"U{i:06d}"
            created = _d(start, -rng.randint(10, 400))
            self.users.append(
                {
                    "user_id": uid,
                    "country": country,
                    "program_id": prog.program_id,
                    "kyc_level": kyc,
                    "credit_score": score,
                    "created_date": created,
                    "status": "active",
                }
            )
            factor = 0.6 + (score - 560) / 280 * 0.9
            line = int(prog.initial_line_minor * factor)
            acc = {
                "account_id": f"A{i:06d}",
                "user_id": uid,
                "program_id": prog.program_id,
                "currency": prog.billing_currency,
                "credit_line_minor": line,
                "cycle_day": 1 + rng.randrange(28),
                "status": "active",
                "opened_date": created,
            }
            self.accounts.append(acc)
            ctype = "virtual" if rng.random() < 0.9 else "physical"
            card = {
                "card_id": f"C{i:06d}",
                "user_id": uid,
                "account_id": acc["account_id"],
                "card_type": ctype,
                "status": "active",
                "issued_date": created,
                "program_id": prog.program_id,
            }
            self.cards.append(card)
            pan = make_pan(rng)
            while (
                pan in used_pans
            ):  # at a large scale there are collisions (birthday paradox): unique PAN per card
                pan = make_pan(rng)
            used_pans.add(pan)
            self.pans[card["card_id"]] = pan
        self.user_by_id = {u["user_id"]: u for u in self.users}
        self.counts.update(users=len(self.users), cards=len(self.cards), merchants=len(self.merchants))

    # ------------------------------------------------------------------ E2-S2 autorizaciones
    def authorizations(self) -> None:
        rng = self.rng("auths")
        cfg = self.cfg
        self.auths: list[dict] = []  # internal record (not written as is)
        self.events: list[dict] = []  # authorizer events
        available = {a["account_id"]: a["credit_line_minor"] for a in self.accounts}
        for di in range(cfg.days):
            day = _d(cfg.start, di)
            for card in self.cards:
                u = self.user_by_id[card["user_id"]]
                n = self._poisson(rng, cfg.auths_per_user_day)
                for _ in range(n):
                    self.auths.append(self._one_auth(rng, day, di, card, u, available))
        self.counts["auths"] = len(self.auths)

    # ------------------------------------------------------------------ E2-S8 ambiguous authorizations
    def _clone_auth(self, rng, a: dict, txn_minor: int, minutes: int) -> dict:
        """A second, real authorization on the same card and merchant (its own events and approval code)."""
        evs = {e["event_type"]: e for e in self.events if e.get("auth_id") == a["auth_id"]}
        bill, fx = convert_minor(
            txn_minor,
            a["txn_ccy"],
            a["bill_ccy"],
            self.rate(a["day"], a["txn_ccy"]),
            self.rate(a["day"], a["bill_ccy"]),
        )
        ts = a["ts"] + timedelta(minutes=minutes)
        if ts.date().isoformat() != a["day"]:
            ts = a["ts"] - timedelta(minutes=minutes)
        auth_id, approval = _uuid(rng), _ref(rng)
        req = dict(evs["auth_request"])
        req.update(
            event_id=_uuid(rng),
            event_ts=ts.isoformat(),
            auth_id=auth_id,
            txn_amount_minor=txn_minor,
            billing_amount_minor=bill,
            fx_rate=fx,
            installments=1,
        )
        resp = dict(evs["auth_response"])
        resp.update(
            event_id=_uuid(rng),
            event_ts=(ts + timedelta(milliseconds=rng.randint(80, 900))).isoformat(),
            auth_id=auth_id,
            approval_code=approval,
        )
        self.events += [req, resp]
        b = dict(a)
        b.update(
            auth_id=auth_id, ts=ts, txn_minor=txn_minor, bill_minor=bill, fx_rate=fx, approval_code=approval
        )
        return b

    def ambiguous_auths(self) -> None:
        """Adds the second authorization of the twin and multi-candidate cases, and tags the bases (E2-S8)."""
        rng = self.rng("ambiguous-auths")
        last = _d(self.cfg.start, self.cfg.horizon - 1)
        base = [
            a
            for a in self.auths
            if a["approved"] and not a["reversed"] and not a["incremental_txn"] and a["ts"].hour < 22
        ]
        used: set[str] = set()

        def pick(typ, items):
            items = [a for a in items if a["auth_id"] not in used]
            chosen = [items[i] for i in sorted(self._select(self.rng(f"sel-{typ}"), items, typ))]
            used.update(a["auth_id"] for a in chosen)
            return chosen

        for a in pick("ambiguous_twin_purchase", base):
            twin = self._clone_auth(rng, a, a["txn_minor"], rng.randint(3, 90))
            a["_ambig"] = twin["_ambig"] = ("twin", a["auth_id"])
            self.auths.append(twin)
        tip_base = [a for a in base if a["merchant"]["mcc"] in TIP_MCCS]
        for a in pick("ambiguous_multi_candidate", tip_base):
            # the other authorization is a bit smaller: the presented amount fits it as a tip (2-8%)
            other = self._clone_auth(rng, a, max(1, int(a["txn_minor"] / (1 + rng.uniform(0.02, 0.08)))), 45)
            a["_ambig"] = ("multi", a["auth_id"], other["auth_id"])
            other["_ambig"] = ("multi_unpresented", a["auth_id"])
            self.auths.append(other)
        for a in pick("ambiguous_partial_presentments", [a for a in base if a["txn_minor"] >= 10]):
            a["_ambig"] = ("partial", a["auth_id"])
        late_ok = [a for a in base if _d(a["day"], MATCH_WINDOW_DAYS + 2) <= last]
        for a in pick("late_out_of_window", late_ok):
            a["_ambig"] = ("late_out", a["auth_id"])
        self.counts["auths"] = len(self.auths)

    @staticmethod
    def _poisson(rng: random.Random, lam: float) -> int:
        k, p, L = 0, 1.0, math.exp(-lam)
        while True:
            p *= rng.random()
            if p <= L:
                return k
            k += 1

    def _event_ts(self, rng: random.Random, day: str) -> datetime:
        r = rng.random()
        if r < 0.35:
            minutes = rng.gauss(12.75 * 60, 50)  # almuerzo
        elif r < 0.75:
            minutes = rng.gauss(20.75 * 60, 60)  # cena
        else:
            minutes = rng.uniform(7 * 60, 23.9 * 60)
        minutes = min(max(minutes, 0), 24 * 60 - 1)
        return datetime.fromisoformat(day) + timedelta(minutes=minutes, seconds=rng.randint(0, 59))

    def _one_auth(self, rng, day, di, card, u, available) -> dict:
        prog = self.programs[u["country"]]
        home = u["country"]
        r = rng.random()
        if r < 0.5:
            m = self.by_country[home][0]  # QuickBite
        elif r < 0.95:
            m = rng.choice(self.by_country[home][1:])
        else:
            m = rng.choice(self.by_country["US"])
        median = MCCS[m["mcc"]][1]
        usd = max(1.0, rng.lognormvariate(math.log(median), 0.55))
        txn_ccy = m["currency"]
        txn_minor = to_minor(usd * self.rate(day, txn_ccy), txn_ccy)
        bill_ccy = prog.billing_currency
        bill_minor, fx_rate = convert_minor(
            txn_minor, txn_ccy, bill_ccy, self.rate(day, txn_ccy), self.rate(day, bill_ccy)
        )
        ts = self._event_ts(rng, day)
        auth_id = _uuid(rng)
        inst = 1
        if prog.installments_enabled and m["mcc"] in ("5411", "5999", "5812") and rng.random() < 0.15:
            inst = rng.choice([n for n in (3, 6, 12) if n <= prog.installments_max] or [1])
        acc = card["account_id"]
        if bill_minor > available[acc]:
            approved, reason = False, "insufficient_funds"
        elif rng.random() < 0.02:
            approved, reason = False, "suspected_fraud"
        elif rng.random() < 0.01:
            approved, reason = False, "invalid_cvv"
        else:
            approved, reason = True, None
        if approved:
            available[acc] -= bill_minor
        req = {
            "event_id": _uuid(rng),
            "event_type": "auth_request",
            "event_ts": ts.isoformat(),
            "region": rng.choice(REGIONS),
            "auth_id": auth_id,
            "card_id": card["card_id"],
            "account_id": acc,
            "merchant_id": m["merchant_id"],
            "mcc": m["mcc"],
            "merchant_country": m["country"],
            "txn_amount_minor": txn_minor,
            "txn_currency": txn_ccy,
            "billing_amount_minor": bill_minor,
            "billing_currency": bill_ccy,
            "fx_rate": fx_rate,
            "installments": inst,
            "entry_mode": "ecommerce" if card["card_type"] == "virtual" else "chip",
            "schema_version": "v1",
        }
        if di >= self.cfg.wallet_v2_from_day and rng.random() < 0.3:
            req["schema_version"] = "v2"  # cambio compatible: campo opcional nuevo
            req["wallet_type"] = rng.choice(["agentic", "device_wallet", "none"])
        approval = _ref(rng) if approved else None
        resp = {
            "event_id": _uuid(rng),
            "event_type": "auth_response",
            "event_ts": (ts + timedelta(milliseconds=rng.randint(80, 900))).isoformat(),
            "region": req["region"],
            "auth_id": auth_id,
            "approved": approved,
            "response_code": "00"
            if approved
            else {"insufficient_funds": "51", "suspected_fraud": "59", "invalid_cvv": "82"}[reason],
            "decline_reason": reason,
            "approval_code": approval,
            "schema_version": "v1",
        }
        self.events += [req, resp]
        a = {
            "auth_id": auth_id,
            "day": day,
            "di": di,
            "ts": ts,
            "card_id": card["card_id"],
            "account_id": acc,
            "merchant": m,
            "txn_minor": txn_minor,
            "txn_ccy": txn_ccy,
            "bill_minor": bill_minor,
            "bill_ccy": bill_ccy,
            "fx_rate": fx_rate,
            "approved": approved,
            "approval_code": approval,
            "reversed": False,
            "incremental_txn": 0,
            "incremental_bill": 0,
            "region": req["region"],
            "rail": prog.settlement_rail,
        }
        if (
            approved and m["mcc"] == "4121" and rng.random() < 0.25
        ):  # ride with waiting time: incremental authorization
            add_txn = max(1, int(txn_minor * rng.uniform(0.05, 0.3)))
            add_bill, _ = convert_minor(
                add_txn, txn_ccy, bill_ccy, self.rate(day, txn_ccy), self.rate(day, bill_ccy)
            )
            a["incremental_txn"], a["incremental_bill"] = add_txn, add_bill
            event_id = _uuid(rng)
            # a ride can cross midnight: the incremental authorization then arrives the next day, possibly after the
            # presentment that already includes it (E5-S7)
            inc_ts = ts + timedelta(minutes=rng.randint(5, 40))
            a["inc_day"] = inc_ts.date().isoformat()
            self.events.append(
                {
                    "event_id": event_id,
                    "event_type": "incremental_auth",
                    "event_ts": inc_ts.isoformat(),
                    "region": req["region"],
                    "auth_id": auth_id,
                    "add_txn_amount_minor": add_txn,
                    "add_billing_amount_minor": add_bill,
                    "schema_version": "v1",
                }
            )
        elif approved and rng.random() < 0.04:  # full reversal (order cancelled)
            a["reversed"] = True
            available[acc] += bill_minor
            self.events.append(
                {
                    "event_id": _uuid(rng),
                    "event_type": "reversal",
                    "event_ts": (ts + timedelta(minutes=rng.randint(1, 600))).isoformat(),
                    "region": req["region"],
                    "auth_id": auth_id,
                    "reversal_amount_minor": txn_minor,
                    "currency": txn_ccy,
                    "reason": rng.choice(["order_cancelled", "merchant_void"]),
                    "schema_version": "v1",
                }
            )
        return a

    # ------------------------------------------------------------------ E2-S3 network: presentments and settlement
    def network(self) -> None:
        rng = self.rng("network")
        cfg = self.cfg
        presentable = [a for a in self.auths if a["approved"] and not a["reversed"] and "_ambig" not in a]
        sel = {
            t: self._select(self.rng(f"sel-{t}"), presentable, t)
            for t in ("missing_presentment", "late_presentment")
        }
        sel["late_presentment"] -= sel["missing_presentment"]
        self.presentments: list[dict] = []
        last_day = _d(cfg.start, cfg.horizon - 1)
        for i, a in enumerate(presentable):
            if i in sel["missing_presentment"]:
                self._truth(
                    "missing_presentment", "auth", a["auth_id"], a["day"], a["bill_minor"], a["bill_ccy"]
                )
                continue
            if i in sel["late_presentment"]:
                lag = rng.randint(*LATE_LAG)
            else:
                lag = _pick(rng, dict(NORMAL_LAG))
            pday = _d(a["day"], lag)
            if pday > last_day:
                continue
            p = self._presentment(
                rng, a, pday, a["txn_minor"] + a["incremental_txn"], a["bill_minor"] + a["incremental_bill"]
            )
            if a["incremental_txn"] and a.get("inc_day", a["day"]) > pday:
                self._truth(
                    "incremental_after_midnight",
                    "presentment",
                    p["presentment_id"],
                    pday,
                    a["incremental_bill"],
                    a["bill_ccy"],
                    {"auth_id": a["auth_id"], "incremental_day": a["inc_day"]},
                )
            if i in sel["late_presentment"]:
                self._truth(
                    "late_presentment",
                    "auth",
                    a["auth_id"],
                    pday,
                    p["billing_amount_minor"],
                    p["billing_currency"],
                )
            self.presentments.append(p)

        # tips: presentment above the authorization, in an MCC with tips
        tip_cands = [
            p
            for p in self.presentments
            if p["mcc"] in TIP_MCCS and p["_auth"]["incremental_txn"] == 0 and not p["_late"]
        ]
        for j in self._select(self.rng("sel-tip"), tip_cands, "amount_mismatch_tip"):
            p = tip_cands[j]
            a = p["_auth"]
            tip = max(1, int(a["txn_minor"] * rng.uniform(0.05, 0.18)))
            p["txn_amount_minor"] += tip
            p["billing_amount_minor"], _ = convert_minor(
                p["txn_amount_minor"],
                a["txn_ccy"],
                a["bill_ccy"],
                self.rate(a["day"], a["txn_ccy"]),
                self.rate(a["day"], a["bill_ccy"]),
            )
            p["interchange_fee_minor"] = self._fee(p["billing_amount_minor"])
            p["_anomaly"] = "amount_mismatch_tip"
            self._truth(
                "amount_mismatch_tip",
                "presentment",
                p["presentment_id"],
                p["presentment_date"],
                p["billing_amount_minor"] - a["bill_minor"],
                a["bill_ccy"],
            )

        # FX: the network bills with the presentment-day rate instead of the authorization-day rate
        fx_cands = []
        for p in self.presentments:
            a = p["_auth"]
            if a["txn_ccy"] == a["bill_ccy"] or p.get("_anomaly") or a["incremental_txn"]:
                continue
            newbill, _ = convert_minor(
                p["txn_amount_minor"],
                a["txn_ccy"],
                a["bill_ccy"],
                self.rate(p["presentment_date"], a["txn_ccy"]),
                self.rate(p["presentment_date"], a["bill_ccy"]),
            )
            if abs(newbill - p["billing_amount_minor"]) >= 2:
                fx_cands.append((p, newbill))
        for j in self._select(self.rng("sel-fx"), fx_cands, "amount_mismatch_fx"):
            p, newbill = fx_cands[j]
            diff = newbill - p["billing_amount_minor"]
            p["billing_amount_minor"] = newbill
            p["interchange_fee_minor"] = self._fee(newbill)
            p["_anomaly"] = "amount_mismatch_fx"
            self._truth(
                "amount_mismatch_fx",
                "presentment",
                p["presentment_id"],
                p["presentment_date"],
                diff,
                p["billing_currency"],
            )

        self._fx_edges()

        # duplicates: the network presents the same thing twice
        dup_cands = [p for p in self.presentments if not p.get("_anomaly") and not p["_late"]]
        dups = []
        for j in sorted(self._select(self.rng("sel-dup"), dup_cands, "duplicate_presentment")):
            src = dup_cands[j]
            d = dict(src)
            d["presentment_id"] = _uuid(rng)
            d["presentment_date"] = _d(
                src["presentment_date"], 1
            )  # the network presents again in the next file
            d["batch_id"] = f"B{d['presentment_date'].replace('-', '')}-{d['billing_currency']}"
            d["_anomaly"] = "duplicate_presentment"
            dups.append(d)
            self._truth(
                "duplicate_presentment",
                "presentment",
                d["presentment_id"],
                d["presentment_date"],
                d["billing_amount_minor"],
                d["billing_currency"],
            )
        self.presentments += dups

        # orphans: presentment without an authorization (missing reference, random merchant/amount)
        n_orph = max(MIN_PER_TYPE, math.ceil(len(self.presentments) * cfg.rates["orphan_presentment"]))
        for _ in range(n_orph):
            card = rng.choice(self.cards)
            u = self.user_by_id[card["user_id"]]
            m = rng.choice(self.by_country[u["country"]][1:])
            day = _d(cfg.start, rng.randrange(cfg.days))
            prog = self.programs[u["country"]]
            txn = to_minor(rng.uniform(3, 90) * self.rate(day, m["currency"]), m["currency"])
            bill, fx = convert_minor(
                txn,
                m["currency"],
                prog.billing_currency,
                self.rate(day, m["currency"]),
                self.rate(day, prog.billing_currency),
            )
            fake = {
                "auth_id": None,
                "day": day,
                "card_id": card["card_id"],
                "merchant": m,
                "txn_ccy": m["currency"],
                "bill_ccy": prog.billing_currency,
                "approval_code": _ref(rng),
                "rail": prog.settlement_rail,
                "incremental_txn": 0,
            }
            p = self._presentment(rng, fake, _d(day, 1), txn, bill)
            p["_anomaly"] = "orphan_presentment"
            self.presentments.append(p)
            self._truth(
                "orphan_presentment",
                "presentment",
                p["presentment_id"],
                p["presentment_date"],
                bill,
                prog.billing_currency,
            )

        self._ambiguous_presentments()
        self.presentments.sort(key=lambda p: (p["presentment_date"], p["presentment_id"]))
        self.counts["presentments"] = len(self.presentments)
        self._settlement(rng)

    def _fx_edges(self) -> None:
        """The network bills with its own FX rate: the difference to the presentment-day rate is +1 or +2 minor units."""
        rng = self.rng("fx-edge")
        cands = [
            p
            for p in self.presentments
            if p["txn_currency"] != p["billing_currency"]
            and not p.get("_anomaly")
            and not p["_late"]
            and not p["_auth"]["incremental_txn"]
        ]
        for n, j in enumerate(
            sorted(self._select(self.rng("sel-fx_tolerance_edge"), cands, "fx_tolerance_edge"))
        ):
            p, a = cands[j], cands[j]["_auth"]
            expected, _ = convert_minor(
                p["txn_amount_minor"],
                a["txn_ccy"],
                a["bill_ccy"],
                self.rate(p["presentment_date"], a["txn_ccy"]),
                self.rate(p["presentment_date"], a["bill_ccy"]),
            )
            side = "inside" if n % 2 == 0 else "outside"
            delta = (
                FX_EDGE_TOLERANCE_MINOR if side == "inside" else FX_EDGE_TOLERANCE_MINOR + 1
            ) * rng.choice([1, -1])
            new = expected + delta
            if new == p["billing_amount_minor"]:  # the day's rate already moved it by delta: go the other way
                delta, new = -delta, expected - delta
            diff = new - p["billing_amount_minor"]
            p["billing_amount_minor"] = new
            p["interchange_fee_minor"] = self._fee(new)
            p["_anomaly"] = "fx_tolerance_edge"
            self._truth(
                "fx_tolerance_edge",
                "presentment",
                p["presentment_id"],
                p["presentment_date"],
                diff,
                p["billing_currency"],
                {"side": side, "minor_units_from_presentment_day_rate": delta, "cause": "fx"},
            )

    def _ambiguous_presentments(self) -> None:
        """Presentments of the ambiguous authorizations tagged by ambiguous_auths (E2-S8)."""
        rng = self.rng("ambiguous-network")
        groups: dict[tuple, list] = {}
        for a in self.auths:
            if "_ambig" in a:
                groups.setdefault(a["_ambig"][:2], []).append(a)
        for key, auths in sorted(groups.items(), key=lambda kv: kv[0]):
            kind = key[0]
            if kind == "twin":
                pday = _d(auths[0]["day"], 1)
                ids = [a["auth_id"] for a in auths]
                for a in auths:
                    p = self._presentment(rng, a, pday, a["txn_minor"], a["bill_minor"])
                    p["auth_ref"], p["_anomaly"] = "", "ambiguous_twin_purchase"
                    self.presentments.append(p)
                    self._truth(
                        "ambiguous_twin_purchase",
                        "presentment",
                        p["presentment_id"],
                        pday,
                        p["billing_amount_minor"],
                        p["billing_currency"],
                        {"auth_ids": ids, "true_auth_id": a["auth_id"]},
                    )
            elif kind == "multi":
                (a,) = auths
                other = a["_ambig"][2]
                pday = _d(a["day"], rng.choice([0, 1, 2]))
                p = self._presentment(rng, a, pday, a["txn_minor"], a["bill_minor"])
                p["auth_ref"], p["_anomaly"] = "", "ambiguous_multi_candidate"
                self.presentments.append(p)
                self._truth(
                    "ambiguous_multi_candidate",
                    "presentment",
                    p["presentment_id"],
                    pday,
                    p["billing_amount_minor"],
                    p["billing_currency"],
                    {
                        "auth_ids": [a["auth_id"], other],
                        "true_auth_id": a["auth_id"],
                        "never_presented": other,
                    },
                )
            elif kind == "partial":
                (a,) = auths
                pday = _d(a["day"], 1)
                share = rng.uniform(0.3, 0.7)
                t1 = max(1, int(a["txn_minor"] * share))
                b1 = max(1, int(a["bill_minor"] * share))
                if 2 * t1 == a["txn_minor"]:  # two equal halves would look like a duplicate, not a partial
                    t1 += 1
                parts = [(t1, b1), (a["txn_minor"] - t1, a["bill_minor"] - b1)]
                ps = [self._presentment(rng, a, pday, t, b) for t, b in parts]
                for p in ps:
                    p["auth_ref"], p["_anomaly"] = a["approval_code"], "ambiguous_partial_presentments"
                    self.presentments.append(p)
                for p in ps:
                    self._truth(
                        "ambiguous_partial_presentments",
                        "presentment",
                        p["presentment_id"],
                        pday,
                        p["billing_amount_minor"],
                        p["billing_currency"],
                        {
                            "auth_ids": [a["auth_id"]],
                            "true_auth_id": a["auth_id"],
                            "presentment_ids": [x["presentment_id"] for x in ps],
                        },
                    )
            elif kind == "late_out":
                (a,) = auths
                lag = rng.randint(MATCH_WINDOW_DAYS + 1, MATCH_WINDOW_DAYS + 2)
                pday = _d(a["day"], lag)
                p = self._presentment(rng, a, pday, a["txn_minor"], a["bill_minor"])
                p["auth_ref"], p["_anomaly"] = "", "late_out_of_window"
                self.presentments.append(p)
                self._truth(
                    "late_out_of_window",
                    "presentment",
                    p["presentment_id"],
                    pday,
                    p["billing_amount_minor"],
                    p["billing_currency"],
                    {"auth_ids": [a["auth_id"]], "true_auth_id": a["auth_id"], "lag_days": lag},
                )

    @staticmethod
    def _fee(bill_minor: int) -> int:
        return int(round(bill_minor * 0.015))  # synthetic interchange 1.5%

    def _presentment(self, rng, a, pday, txn_minor, bill_minor) -> dict:
        ref = a["approval_code"]
        if rng.random() < MISSING_REF_RATE:
            ref = ""
        return {
            "presentment_id": _uuid(rng),
            "auth_ref": ref,
            "pan": self.pans[a["card_id"]],
            "merchant_id": a["merchant"]["merchant_id"],
            "mcc": a["merchant"]["mcc"],
            "txn_date": a["day"],
            "presentment_date": pday,
            "txn_amount_minor": txn_minor,
            "txn_currency": a["txn_ccy"],
            "billing_amount_minor": bill_minor,
            "billing_currency": a["bill_ccy"],
            "interchange_fee_minor": self._fee(bill_minor),
            "batch_id": f"B{pday.replace('-', '')}-{a['bill_ccy']}",
            "_auth": a,
            "_rail": a["rail"],
            "_late": (date.fromisoformat(pday) - date.fromisoformat(a["day"])).days > 3,
        }

    def _settlement(self, rng) -> None:
        batches: dict[str, dict] = {}
        for p in self.presentments:
            b = batches.setdefault(
                p["batch_id"],
                {
                    "batch_id": p["batch_id"],
                    "presentment_date": p["presentment_date"],
                    "settlement_date": _d(p["presentment_date"], 1),
                    "currency": p["billing_currency"],
                    "rail": "usdc" if p["billing_currency"] == "USD" else "fiat",
                    "presentment_count": 0,
                    "gross_minor": 0,
                    "fees_minor": 0,
                },
            )
            b["presentment_count"] += 1
            b["gross_minor"] += p["billing_amount_minor"]
            b["fees_minor"] += p["interchange_fee_minor"]
        rows = sorted(batches.values(), key=lambda b: b["batch_id"])
        for b in rows:
            b["net_minor"] = b["gross_minor"] - b["fees_minor"]
        short = self._select(self.rng("sel-short"), rows, "settlement_short")
        for j in short:
            b = rows[j]
            cut = max(1, int(b["net_minor"] * rng.uniform(0.01, 0.05)))
            b["net_minor"] -= cut
            self._truth("settlement_short", "batch", b["batch_id"], b["settlement_date"], cut, b["currency"])
        self.settlements = rows

        # E2-S4: on-chain USDC settlement of the USD batches
        usdc = [b for b in rows if b["rail"] == "usdc"]
        miss = self._select(self.rng("sel-usdc-miss"), usdc, "usdc_missing")
        diff = self._select(self.rng("sel-usdc-diff"), usdc, "usdc_amount_diff") - miss
        self.usdc = []
        for j, b in enumerate(usdc):
            units = usd_cents_to_usdc_units(b["net_minor"])
            if j in miss:
                self._truth(
                    "usdc_missing", "batch", b["batch_id"], b["settlement_date"], b["net_minor"], "USD"
                )
                continue
            if j in diff:
                delta = max(10_000, int(units * rng.uniform(0.002, 0.02)))
                units -= delta
                self._truth(
                    "usdc_amount_diff", "batch", b["batch_id"], b["settlement_date"], delta // 10_000, "USD"
                )
            delay_days = 0 if rng.random() < 0.85 else rng.randint(1, 2)  # delayed confirmation
            block_ts = datetime.fromisoformat(b["settlement_date"]) + timedelta(
                days=delay_days, hours=rng.randint(0, 23), minutes=rng.randint(0, 59)
            )
            self.usdc.append(
                {
                    "tx_hash": "0x" + hashlib.sha256(f"{self.cfg.seed}:{b['batch_id']}".encode()).hexdigest(),
                    "block_ts": block_ts.isoformat(),
                    "block_number": 21_000_000 + len(self.usdc) * 37,
                    "token": "USDC",
                    "amount_units": units,
                    "decimals": 6,
                    "from_wallet": "0xNETWORK000000000000000000000000000000aa",
                    "to_wallet": "0xISSUERQB00000000000000000000000000000bb",
                    "memo": f"settlement:{b['batch_id']}",
                }
            )
        self.counts["settlement_batches"] = len(rows)
        self.counts["usdc_transfers"] = len(self.usdc)

    # ------------------------------------------------------------------ anomalies on events
    def event_anomalies(self) -> None:
        rng = self.rng("event-anomalies")
        rev_count = sum(1 for e in self.events if e["event_type"] == "reversal")
        n = max(MIN_PER_TYPE, math.ceil(rev_count * self.cfg.rates["reversal_without_auth"]))
        for _ in range(n):
            day = _d(self.cfg.start, rng.randrange(self.cfg.days))
            ts = self._event_ts(rng, day)
            e = {
                "event_id": _uuid(rng),
                "event_type": "reversal",
                "event_ts": ts.isoformat(),
                "region": rng.choice(REGIONS),
                "auth_id": _uuid(rng),
                "reversal_amount_minor": rng.randint(500, 9000),
                "currency": "MXN",
                "reason": "merchant_void",
                "schema_version": "v1",
            }
            self.events.append(e)
            self._truth(
                "reversal_without_auth", "event", e["event_id"], day, e["reversal_amount_minor"], "MXN"
            )

    def cross_region_dupes(self) -> None:
        """Same event_id published from both regions (active-active)."""
        rng = self.rng("xregion")
        idx = self._select(rng, self.events, "cross_region_duplicate_event")
        extra = []
        for j in sorted(idx):
            e = dict(self.events[j])
            e["region"] = REGIONS[1] if e["region"] == REGIONS[0] else REGIONS[0]
            extra.append(e)
            self._truth("cross_region_duplicate_event", "event", e["event_id"], e["event_ts"][:10])
        self.events += extra

    # ------------------------------------------------------------------ E2-S6 consola / call center
    def credit(self) -> None:
        from cardplat.synth.credit import simulate

        ev, self.collection_ops, self.positions = simulate(self)
        self.events += ev
        self.counts["credit_events"] = len(ev)
        self.counts["credit_positions"] = len(self.positions)

    def ops_events(self) -> None:
        rng = self.rng("ops")
        cfg = self.cfg
        self.ops = list(getattr(self, "collection_ops", []))  # blocks from the collections engine (E2-S5)
        actors = [f"agente.ficticio.{i:02d}" for i in range(1, 9)] + ["ops-console"]
        blocked: dict[str, str] = {}
        for di in range(cfg.days):
            day = _d(cfg.start, di)
            for card in rng.sample(self.cards, max(2, len(self.cards) // 250)):
                cid = card["card_id"]
                ts = datetime.fromisoformat(day) + timedelta(minutes=rng.randint(8 * 60, 22 * 60))
                if cid in blocked and rng.random() < 0.6:
                    ev = {"event_type": "card_unblocked", "reason": "user_request"}
                    blocked.pop(cid)
                elif rng.random() < 0.1:
                    ev = {
                        "event_type": "manual_adjustment",
                        "reason": rng.choice(["goodwill", "fee_reversal"]),
                        "amount_minor": rng.randint(100, 3000),
                        "currency": self.programs[
                            self.user_by_id[card["user_id"]]["country"]
                        ].billing_currency,
                    }
                else:
                    reason = rng.choice(["fraud", "lost", "user_request", "user_request"])
                    ev = {"event_type": "card_blocked", "reason": reason}
                    blocked[cid] = reason
                e = {
                    "event_id": _uuid(rng),
                    "event_ts": ts.isoformat(),
                    "region": rng.choice(REGIONS),
                    "card_id": cid,
                    "user_id": card["user_id"],
                    "actor": rng.choice(actors),
                    "schema_version": "v1",
                    **ev,
                }
                self.ops.append(e)
        # schema drift: from drift_from_day a producer publishes v2 with `reason` renamed to `block_reason`
        cands = [i for i, e in enumerate(self.ops) if e["event_ts"][:10] >= _d(cfg.start, cfg.drift_from_day)]
        k = max(MIN_PER_TYPE, math.ceil(len(cands) * cfg.rates["schema_drift"]))
        for i in sorted(rng.sample(cands, min(k, len(cands)))):
            e = self.ops[i]
            e["block_reason"] = e.pop("reason")
            e["schema_version"] = "v2"
            self._truth("schema_drift", "event", e["event_id"], e["event_ts"][:10])
        self.events += self.ops
        self.counts["ops_events"] = len(self.ops)

    # ------------------------------------------------------------------ escritura
    def write(self, lake: Path) -> dict:
        land = lake / "landing"
        # internal: per day and region
        by_part: dict[tuple, list] = {}
        for e in self.events:
            by_part.setdefault((e["event_ts"][:10], e["region"]), []).append(e)
        for (day, region), evs in sorted(by_part.items()):
            d = land / "internal" / "events" / f"date={day}" / f"region={region}"
            d.mkdir(parents=True, exist_ok=True)
            evs.sort(key=lambda e: (e["event_ts"], e["event_id"]))
            (d / "events.jsonl").write_text("".join(json.dumps(e, sort_keys=True) + "\n" for e in evs))
        # entities (snapshot of the account system, no PAN)
        ent = land / "internal" / "entities"
        ent.mkdir(parents=True, exist_ok=True)
        for name, rows in (
            ("users", self.users),
            ("accounts", self.accounts),
            ("cards", self.cards),
            ("merchants", self.merchants),
        ):
            (ent / f"{name}.jsonl").write_text("".join(json.dumps(r, sort_keys=True) + "\n" for r in rows))
        # red
        net = land / "network"
        net.mkdir(parents=True, exist_ok=True)
        self._csv(
            net / f"card_issuance_{self.cfg.start}.csv",
            [
                {
                    "card_id": c["card_id"],
                    "pan": self.pans[c["card_id"]],
                    "card_type": c["card_type"],
                    "issued_date": c["issued_date"],
                }
                for c in self.cards
            ],
        )
        pcols = [
            "presentment_id",
            "auth_ref",
            "pan",
            "merchant_id",
            "mcc",
            "txn_date",
            "presentment_date",
            "txn_amount_minor",
            "txn_currency",
            "billing_amount_minor",
            "billing_currency",
            "interchange_fee_minor",
            "batch_id",
        ]
        by_day: dict[str, list] = {}
        for p in self.presentments:
            by_day.setdefault(p["presentment_date"], []).append({k: p[k] for k in pcols})
        for i in range(self.cfg.horizon):
            day = _d(self.cfg.start, i)
            self._csv(net / f"presentments_{day}.csv", by_day.get(day, []), pcols)
        scols = [
            "batch_id",
            "presentment_date",
            "settlement_date",
            "currency",
            "rail",
            "presentment_count",
            "gross_minor",
            "fees_minor",
            "net_minor",
        ]
        s_by_day: dict[str, list] = {}
        for b in self.settlements:
            s_by_day.setdefault(b["settlement_date"], []).append({k: b[k] for k in scols})
        for i in range(self.cfg.horizon):
            day = _d(self.cfg.start, i)
            self._csv(net / f"settlement_{day}.csv", s_by_day.get(day, []), scols)
        # usdc
        u_by_day: dict[str, list] = {}
        for t in self.usdc:
            u_by_day.setdefault(t["block_ts"][:10], []).append(t)
        for day, rows in sorted(u_by_day.items()):
            d = land / "usdc" / f"date={day}"
            d.mkdir(parents=True, exist_ok=True)
            (d / "transfers.jsonl").write_text("".join(json.dumps(r, sort_keys=True) + "\n" for r in rows))
        # daily positions of the credit engine (E2-S5)
        by_pos: dict[str, list] = {}
        for r in getattr(self, "positions", []):
            by_pos.setdefault(r["date"], []).append(r)
        for day, rows in sorted(by_pos.items()):
            d = land / "internal" / "credit" / f"date={day}"
            d.mkdir(parents=True, exist_ok=True)
            (d / "positions.jsonl").write_text("".join(json.dumps(r, sort_keys=True) + "\n" for r in rows))
        # referencia
        ref = land / "reference"
        ref.mkdir(parents=True, exist_ok=True)
        self._csv(ref / "fx_rates.csv", self.fx_rows)
        self._csv(ref / "inflation_index.csv", self.infl_rows)
        (ref / "programs.json").write_text(
            json.dumps(
                {c: p.model_dump() for c, p in sorted(self.programs.items())}, indent=2, sort_keys=True
            )
        )
        (ref / "synth_config.json").write_text(
            json.dumps(
                {
                    "seed": self.cfg.seed,
                    "start": self.cfg.start,
                    "days": self.cfg.days,
                    "users": self.cfg.users,
                    "scenario": self.cfg.scenario,
                    "horizon": self.cfg.horizon,
                    "expiry_days": EXPIRY_DAYS,
                    "tip_mccs": sorted(TIP_MCCS),
                },
                indent=2,
                sort_keys=True,
            )
        )
        # verdad
        tdir = lake / "_truth"
        tdir.mkdir(parents=True, exist_ok=True)
        schema = pa.schema(
            [
                ("anomaly_id", pa.string()),
                ("type", pa.string()),
                ("entity_type", pa.string()),
                ("entity_id", pa.string()),
                ("day", pa.string()),
                ("amount_minor", pa.int64()),
                ("currency", pa.string()),
                ("detail", pa.string()),
            ]
        )
        pq.write_table(pa.Table.from_pylist(self.truth, schema=schema), tdir / "anomalies.parquet")
        # which authorization each presentment really belongs to (None: orphan). Only the verifier reads it.
        links = [
            {"presentment_id": p["presentment_id"], "auth_id": p["_auth"]["auth_id"]}
            for p in sorted(self.presentments, key=lambda p: p["presentment_id"])
        ]
        pq.write_table(
            pa.Table.from_pylist(
                links, schema=pa.schema([("presentment_id", pa.string()), ("auth_id", pa.string())])
            ),
            tdir / "presentment_links.parquet",
        )
        self.counts["truth_anomalies"] = len(self.truth)
        self.counts["events"] = len(self.events)
        return dict(self.counts)

    @staticmethod
    def _csv(path: Path, rows: list[dict], cols: list[str] | None = None) -> None:
        cols = cols or (list(rows[0]) if rows else [])
        buf = io.StringIO()
        w = csv.DictWriter(buf, fieldnames=cols, lineterminator="\n")
        w.writeheader()
        for r in rows:
            w.writerow({k: r.get(k) for k in cols})
        path.write_text(buf.getvalue())

    def run(self, lake: Path) -> dict:
        self.entities()
        self.authorizations()
        self.ambiguous_auths()
        self.credit()
        self.network()
        self.event_anomalies()
        self.ops_events()
        self.cross_region_dupes()
        return self.write(lake)


def generate(lake: Path, **kw) -> dict:
    return Generator(SynthConfig(**kw)).run(lake)
