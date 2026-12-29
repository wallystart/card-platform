"""3-way reconciliation (E5): authorization ↔ network presentment ↔ settlement (fiat CSV / USDC on-chain).

Pure function of silver (+ ingest logs) and of the cut-off date `as_of`: running it again gives the same result.
It does NOT read the ground truth folder of the lake (hard rule 4). No automatic money action: every money
difference stays as a proposal in `pendiente_humano` (hard rule 5).
"""

from __future__ import annotations

import hashlib
import json
from collections import defaultdict
from dataclasses import dataclass
from datetime import date, datetime, timedelta
from pathlib import Path

import duckdb
import pyarrow as pa
import pyarrow.parquet as pq

from cardplat.core.paths import Paths
from cardplat.recon.state import TxnStateMachine

EXPIRY_DAYS = 4  # no presentment after N days → EXPIRED_AUTH + MISSING_PRESENTMENT
NORMAL_MAX_LAG = 3
USDC_CONFIRMATION_TOLERANCE_DAYS = 2
TIP_TOLERANCE = {"5814": 0.20, "5812": 0.25, "4121": 0.20}  # maximum tip % per MCC (policy)
HEURISTIC_WINDOW_DAYS = 10
# Days to wait for an incremental authorization, per MCC (E5-S7). Configurable in config/increment_windows.yaml.
INCREMENT_WINDOWS_FILE = Path(__file__).resolve().parents[3] / "config" / "increment_windows.yaml"


def load_increment_windows(path: Path = INCREMENT_WINDOWS_FILE) -> dict[str, int]:
    import yaml

    if not path.exists():
        return {}
    return {str(mcc): int(days) for mcc, days in (yaml.safe_load(path.read_text()) or {}).items()}


FX_TOLERANCE_MINOR = 1

ACTIONS = {
    "MISSING_PRESENTMENT": "Liberar el saldo retenido de la autorización vencida (propuesta, requiere humano).",
    "ORPHAN_PRESENTMENT": "Disputar con la red / pedir contracargo: presentación sin autorización.",
    "AMOUNT_MISMATCH_TIP": "Aceptar diferencia por propina dentro de tolerancia del MCC.",
    "AMOUNT_MISMATCH_FX": "Ajustar al cliente la diferencia de FX entre autorización y presentación.",
    "AMOUNT_MISMATCH_UNEXPLAINED": "Investigar con el adquirente; posible disputa.",
    "DUPLICATE_PRESENTMENT": "Disputar la presentación duplicada y revertir el cargo duplicado al cliente.",
    "LATE_PRESENTMENT": "Ninguna: la presentación tardía llegó y re-concilió la autorización.",
    "REVERSAL_WITHOUT_AUTH": "Revisar con el autorizador: reversa que no referencia ninguna autorización.",
    "SETTLEMENT_SHORT": "Reclamar a la red la diferencia del lote (pedido de ajuste).",
    "SETTLEMENT_OVER": "Informar a la red el excedente del lote.",
    "SETTLEMENT_MISSING": "Pedir a la red el archivo de liquidación del lote.",
    "USDC_MISSING": "Reclamar la transferencia USDC del lote vencida la tolerancia de confirmación.",
    "USDC_AMOUNT_DIFF": "Reclamar la diferencia on-chain del lote.",
    "CROSS_REGION_DUPLICATE_EVENT": "Ninguna: deduplicado en ingesta.",
    "SCHEMA_DRIFT": "Migrar consumidores a ops_event v2 o pedir al productor volver a v1; re-ingerir DLQ.",
    "LATE_INCREMENT": "Ninguna: la presentación incluye un incremento que llega después; se re-concilia sola.",
    "AMBIGUOUS": "Elegir a mano la autorización entre los candidatos: el conciliador no asigna si hay más de una"
    " lectura posible.",
}
MONETARY = {
    "MISSING_PRESENTMENT",
    "ORPHAN_PRESENTMENT",
    "AMOUNT_MISMATCH_TIP",
    "AMOUNT_MISMATCH_FX",
    "AMOUNT_MISMATCH_UNEXPLAINED",
    "DUPLICATE_PRESENTMENT",
    "REVERSAL_WITHOUT_AUTH",
    "SETTLEMENT_SHORT",
    "SETTLEMENT_OVER",
    "SETTLEMENT_MISSING",
    "USDC_MISSING",
    "USDC_AMOUNT_DIFF",
    "AMBIGUOUS",
}

EXC_SCHEMA = pa.schema(
    [
        ("exception_id", pa.string()),
        ("type", pa.string()),
        ("entity_type", pa.string()),
        ("entity_id", pa.string()),
        ("auth_id", pa.string()),
        ("presentment_id", pa.string()),
        ("batch_id", pa.string()),
        ("card_id", pa.string()),
        ("currency", pa.string()),
        ("amount_at_risk_minor", pa.int64()),
        ("amount_at_risk_usd_minor", pa.int64()),
        ("detected_on", pa.string()),
        ("age_days", pa.int64()),
        ("status", pa.string()),
        ("resolution", pa.string()),
        ("severity", pa.string()),
        ("suggested_action", pa.string()),
        ("proposal_status", pa.string()),
        ("evidence", pa.string()),
        ("as_of", pa.string()),
    ]
)


def _d(x) -> date:
    if isinstance(x, datetime):  # a datetime is also a date: keep only the day
        return x.date()
    return x if isinstance(x, date) else date.fromisoformat(str(x)[:10])


def _eid(typ: str, entity: str) -> str:
    return "EX-" + hashlib.sha1(f"{typ}|{entity}".encode()).hexdigest()[:14]


@dataclass
class ReconResult:
    exceptions: list[dict]
    transactions: list[dict]
    matches: list[dict]
    batches: list[dict]
    as_of: str


class Reconciler:
    def __init__(
        self, paths: Paths, as_of: str | None = None, increment_windows: dict[str, int] | None = None
    ):
        self.paths = paths
        self.increment_windows = load_increment_windows() if increment_windows is None else increment_windows
        s = paths.silver
        q = lambda sql: duckdb.sql(sql).fetchall()  # noqa: E731
        cols = lambda sql: [d[0] for d in duckdb.sql(sql).description]  # noqa: E731

        def load(name):
            sql = f"select * from read_parquet('{s / (name + '.parquet')}')"
            c = cols(sql)
            return [dict(zip(c, r, strict=True)) for r in q(sql)]

        self.txns = load("transactions")
        self.pres = load("presentments")
        self.sett = load("settlements")
        self.usdc = load("usdc_transfers")
        self.revs = load("reversals")
        self.fx = {(str(r["date"]), r["currency"]): r["official_rate"] for r in load("fx_rates")}
        cfg = paths.landing / "reference" / "synth_config.json"
        if (
            as_of is None and cfg.exists()
        ):  # default cut-off: last day of the file horizon (same for batch and daily)
            c = json.loads(cfg.read_text())
            as_of = (date.fromisoformat(c["start"]) + timedelta(days=c["horizon"] - 1)).isoformat()
        if as_of is None:
            days = (
                [_d(p["presentment_date"]) for p in self.pres]
                + [_d(t["auth_date"]) for t in self.txns]
                + [_d(x["settlement_date"]) for x in self.sett]
                + [_d(u["block_date"]) for u in self.usdc]
            )
            as_of = max(days).isoformat()
        self.as_of = as_of
        A = _d(as_of)
        self.txns = [t for t in self.txns if _d(t["auth_date"]) <= A]
        self.pres = [p for p in self.pres if _d(p["presentment_date"]) <= A]
        self.sett = [x for x in self.sett if _d(x["settlement_date"]) <= A]
        self.usdc = [u for u in self.usdc if _d(u["block_date"]) <= A]
        self.revs = [r for r in self.revs if _d(r["reversal_date"]) <= A]
        for t in self.txns:  # an increment that arrives after the cut-off does not exist yet at the cut-off
            inc_ts = t.get("incremental_last_ts")
            t["incremental_date"] = _d(inc_ts) if inc_ts is not None else None
            if t["incremental_date"] is not None and t["incremental_date"] > A:
                t["final_txn_amount_minor"] -= t["incremental_txn_minor"]
                t["final_billing_amount_minor"] -= t["incremental_billing_minor"]
                t["incremental_txn_minor"] = t["incremental_billing_minor"] = 0
                t["incremental_date"] = None
        self.exc: dict[str, dict] = {}

    # ------------------------------------------------------------------ helpers
    def rate(self, day, ccy: str) -> float:
        day = str(day)[:10]
        if (day, ccy) in self.fx:
            return self.fx[(day, ccy)]
        known = sorted(k[0] for k in self.fx if k[1] == ccy and k[0] <= day)
        return self.fx[(known[-1], ccy)] if known else 1.0

    def to_usd_minor(self, amount_minor: int, ccy: str, day) -> int:
        from cardplat.core.money import EXPONENT

        units = amount_minor / 10 ** EXPONENT[ccy]
        return int(round(units / self.rate(day, ccy) * 100))

    def add_exc(
        self,
        typ,
        entity_type,
        entity_id,
        detected_on,
        amount=0,
        ccy="",
        status="open",
        resolution=None,
        evidence=None,
        **refs,
    ):
        eid = _eid(typ, entity_id)
        detected = _d(detected_on)
        monetary = typ in MONETARY and status == "open"
        usd = self.to_usd_minor(abs(int(amount)), ccy, detected) if ccy and amount else 0
        sev = (
            "high"
            if usd >= 10_000
            or typ
            in (
                "SETTLEMENT_SHORT",
                "USDC_MISSING",
                "ORPHAN_PRESENTMENT",
                "DUPLICATE_PRESENTMENT",
                "SCHEMA_DRIFT",
            )
            else ("medium" if monetary else "low")
        )
        self.exc[eid] = {
            "exception_id": eid,
            "type": typ,
            "entity_type": entity_type,
            "entity_id": entity_id,
            "auth_id": refs.get("auth_id"),
            "presentment_id": refs.get("presentment_id"),
            "batch_id": refs.get("batch_id"),
            "card_id": refs.get("card_id"),
            "currency": ccy or None,
            "amount_at_risk_minor": abs(int(amount)),
            "amount_at_risk_usd_minor": usd,
            "detected_on": detected.isoformat(),
            "age_days": (_d(self.as_of) - detected).days,
            "status": status,
            "resolution": resolution,
            "severity": sev,
            "suggested_action": ACTIONS.get(typ, ""),
            "proposal_status": "pendiente_humano"
            if monetary
            else ("no_aplica" if status != "open" else "abierta"),
            "evidence": json.dumps(evidence or {}, sort_keys=True, default=str, ensure_ascii=False),
            "as_of": self.as_of,
        }

    # ------------------------------------------------------------------ E5-S2 auth ↔ presentment
    def match_presentments(self):
        """Two passes; the conciliator does not guess (E5-S6).

        1. Reference (auth_ref = approval_code). One presentment per authorization: match. Copies with the same
           amounts: the first matches, the rest are DUPLICATE. Presentments with different amounts on one
           authorization (partial? extra charge?): AMBIGUOUS, none matches.
        2. Heuristic for presentments without a usable reference, only over authorizations that no reference
           matched: card token + merchant + amount within tolerance + window. One candidate: match. More than one:
           AMBIGUOUS with the candidates. None in the window but one outside it: AMBIGUOUS (out of window).
        """
        auths = {t["auth_id"]: t for t in self.txns if t["approved"]}
        by_code = {t["approval_code"]: t for t in auths.values() if t["approval_code"]}
        by_card = defaultdict(list)
        for t in auths.values():
            by_card[t["card_id"]].append(t)
        order = sorted(self.pres, key=lambda p: (str(p["presentment_date"]), p["presentment_id"]))
        matched: dict[str, dict] = {}  # auth_id -> presentment that reconciled it
        self.ambiguous_auths: dict[str, list[str]] = defaultdict(list)  # auth_id -> ambiguous presentments
        out: dict[str, dict] = {}
        ref_rule = "reference:auth_ref=approval_code"

        by_ref = defaultdict(list)
        for p in order:
            if p["auth_ref"] and p["auth_ref"] in by_code:
                by_ref[by_code[p["auth_ref"]]["auth_id"]].append(p)
        for auth_id, ps in by_ref.items():
            a, first = auths[auth_id], ps[0]
            same = [
                q
                for q in ps[1:]
                if q["txn_amount_minor"] == first["txn_amount_minor"]
                and q["billing_amount_minor"] == first["billing_amount_minor"]
            ]
            if len(same) == len(ps) - 1:
                matched[auth_id] = first
                out[first["presentment_id"]] = self._match(a, first, ref_rule, 1.0)
                for q in same:
                    out[q["presentment_id"]] = self._duplicate(a, q, first, ref_rule, 1.0)
                continue
            for q in ps:
                out[q["presentment_id"]] = self._ambiguous(
                    q,
                    [auth_id],
                    "varias presentaciones con montos distintos para una autorización",
                    ref_rule,
                    presentments=[x["presentment_id"] for x in ps],
                    suma_presentada_txn=sum(x["txn_amount_minor"] for x in ps),
                    autorizado_txn=a["final_txn_amount_minor"],
                )
        ref_matched = set(by_ref)
        heur_rule = "heuristic:card_token+merchant+amount_tol+window"
        for p in order:
            if p["presentment_id"] in out:
                continue
            cands = [a for a in by_card.get(p["card_id"], []) if a["auth_id"] not in ref_matched]
            inside, outside = self._candidates(p, cands)
            free = [a for a, _ in inside if a["auth_id"] not in matched]
            if len(free) == 1:
                a, score = next((a, sc) for a, sc in inside if a["auth_id"] == free[0]["auth_id"])
                matched[a["auth_id"]] = p
                out[p["presentment_id"]] = self._match(a, p, heur_rule, score)
            elif len(free) > 1:
                out[p["presentment_id"]] = self._ambiguous(
                    p, [a["auth_id"] for a in free], "más de una autorización candidata", heur_rule
                )
            elif inside:  # every candidate already has its presentment
                a, score = inside[0]
                first = matched[a["auth_id"]]
                if (
                    len(inside) == 1
                    and first["txn_amount_minor"] == p["txn_amount_minor"]
                    and first["billing_amount_minor"] == p["billing_amount_minor"]
                ):
                    out[p["presentment_id"]] = self._duplicate(a, p, first, heur_rule, score)
                else:
                    out[p["presentment_id"]] = self._ambiguous(
                        p,
                        [a["auth_id"] for a, _ in inside],
                        "los candidatos ya tienen presentación",
                        heur_rule,
                    )
            elif outside:
                out[p["presentment_id"]] = self._ambiguous(
                    p,
                    [a["auth_id"] for a in outside],
                    f"candidato fuera de la ventana de {HEURISTIC_WINDOW_DAYS} días",
                    heur_rule,
                )
            else:
                out[p["presentment_id"]] = self._orphan(p)
        self.matched = matched
        self.auths = auths
        return [out[p["presentment_id"]] for p in order]

    def _candidates(self, p, cands):
        """(candidates in the window with their score, candidates outside the window). Same card and merchant,
        presented amount between the authorized one and its tip tolerance."""
        inside, outside = [], []
        pdate = _d(p["presentment_date"])
        for a in cands:
            if a["merchant_id"] != p["merchant_id"]:
                continue
            base = a["final_txn_amount_minor"]
            diff = (p["txn_amount_minor"] - base) / base if base else 1
            if not (0 <= diff <= TIP_TOLERANCE.get(a["mcc"], 0.0) + 1e-9):
                continue
            lag = (pdate - _d(a["auth_date"])).days
            if lag < 0:
                continue
            if lag > HEURISTIC_WINDOW_DAYS:
                outside.append(a)
                continue
            inside.append((a, round(0.9 - diff - lag * 0.01, 4)))
        inside.sort(key=lambda x: (-x[1], x[0]["auth_id"]))
        outside.sort(key=lambda a: a["auth_id"])
        return inside, outside

    def _refs(self, p, a=None) -> dict:
        return dict(
            presentment_id=p["presentment_id"],
            auth_id=a["auth_id"] if a else None,
            card_id=p["card_id"],
            batch_id=p["batch_id"],
        )

    def _match(self, a, p, rule, score) -> dict:
        outcome = self._classify_amount(a, p, rule)
        return {
            "presentment_id": p["presentment_id"],
            "auth_id": a["auth_id"],
            "rule": rule,
            "score": round(score, 4),
            "outcome": outcome,
        }

    def _duplicate(self, a, p, first, rule, score) -> dict:
        self.add_exc(
            "DUPLICATE_PRESENTMENT",
            "presentment",
            p["presentment_id"],
            p["presentment_date"],
            p["billing_amount_minor"],
            p["billing_currency"],
            evidence={"primera_presentacion": first["presentment_id"], "regla": rule, "mismo_monto": True},
            **self._refs(p, a),
        )
        return {
            "presentment_id": p["presentment_id"],
            "auth_id": a["auth_id"],
            "rule": rule,
            "score": round(score, 4),
            "outcome": "duplicate",
        }

    def _ambiguous(self, p, candidates, why, rule, **extra) -> dict:
        for c in candidates:
            self.ambiguous_auths[c].append(p["presentment_id"])
        self.add_exc(
            "AMBIGUOUS",
            "presentment",
            p["presentment_id"],
            p["presentment_date"],
            p["billing_amount_minor"],
            p["billing_currency"],
            evidence={
                "motivo": why,
                "candidatos": sorted(candidates),
                "regla": rule,
                "auth_ref": p["auth_ref"],
                "card_last4": p["last4"],
                "merchant_id": p["merchant_id"],
                **extra,
            },
            **self._refs(p),
        )
        return {
            "presentment_id": p["presentment_id"],
            "auth_id": None,
            "rule": "ambiguous:" + rule.split(":")[0],
            "score": 0.0,
            "outcome": "ambiguous",
        }

    def _orphan(self, p) -> dict:
        self.add_exc(
            "ORPHAN_PRESENTMENT",
            "presentment",
            p["presentment_id"],
            p["presentment_date"],
            p["billing_amount_minor"],
            p["billing_currency"],
            evidence={
                "auth_ref": p["auth_ref"],
                "card_last4": p["last4"],
                "merchant_id": p["merchant_id"],
                "regla": "sin referencia ni candidato",
            },
            **self._refs(p),
        )
        return {
            "presentment_id": p["presentment_id"],
            "auth_id": None,
            "rule": "none",
            "score": 0.0,
            "outcome": "orphan",
        }

    def _classify_amount(self, a, p, rule) -> str:
        ev = {
            "regla_match": rule,
            "auth_txn": a["final_txn_amount_minor"],
            "pres_txn": p["txn_amount_minor"],
            "auth_bill": a["final_billing_amount_minor"],
            "pres_bill": p["billing_amount_minor"],
        }
        refs = dict(
            presentment_id=p["presentment_id"],
            auth_id=a["auth_id"],
            card_id=a["card_id"],
            batch_id=p["batch_id"],
        )
        dtx = p["txn_amount_minor"] - a["final_txn_amount_minor"]
        dbill = p["billing_amount_minor"] - a["final_billing_amount_minor"]
        pday = _d(p["presentment_date"])
        inc_date = a.get("incremental_date")
        if inc_date is not None and inc_date > pday:  # the increment arrived after the presentment (E5-S7)
            self.add_exc(
                "LATE_INCREMENT",
                "presentment",
                p["presentment_id"],
                pday,
                0,
                p["billing_currency"],
                status="resolved",
                resolution="RESOLVED_LATE_ARRIVAL",
                evidence={**ev, "incremento_llego": inc_date.isoformat(), "presentacion": pday.isoformat()},
                **refs,
            )
        if dtx == 0 and dbill == 0:
            return "exact"
        wait = self.increment_windows.get(str(a["mcc"]), 0)
        until = _d(a["auth_date"]) + timedelta(days=wait)
        if dtx > 0 and wait and not a.get("incremental_txn_minor") and _d(self.as_of) < until:
            # the difference can be an increment that has not arrived yet: wait, do not call it a tip (E5-S7)
            self.add_exc(
                "LATE_INCREMENT",
                "presentment",
                p["presentment_id"],
                pday,
                dbill,
                p["billing_currency"],
                status="pending",
                evidence={
                    **ev,
                    "espera_incremento_hasta": until.isoformat(),
                    "ventana_dias_mcc": wait,
                },
                **refs,
            )
            return "pending_increment"
        if (
            dtx > 0
            and a["mcc"] in TIP_TOLERANCE
            and dtx / a["final_txn_amount_minor"] <= TIP_TOLERANCE[a["mcc"]]
        ):
            self.add_exc(
                "AMOUNT_MISMATCH_TIP",
                "presentment",
                p["presentment_id"],
                p["presentment_date"],
                dbill,
                p["billing_currency"],
                evidence={
                    **ev,
                    "pct": round(dtx / a["final_txn_amount_minor"], 4),
                    "tolerancia": TIP_TOLERANCE[a["mcc"]],
                },
                **refs,
            )
            return "tip"
        if dtx == 0 and a["txn_currency"] != a["billing_currency"]:
            from cardplat.core.money import convert_minor

            pday = p["presentment_date"]
            expected, rate = convert_minor(
                p["txn_amount_minor"],
                a["txn_currency"],
                a["billing_currency"],
                self.rate(pday, a["txn_currency"]),
                self.rate(pday, a["billing_currency"]),
            )
            if abs(expected - p["billing_amount_minor"]) <= FX_TOLERANCE_MINOR:
                self.add_exc(
                    "AMOUNT_MISMATCH_FX",
                    "presentment",
                    p["presentment_id"],
                    pday,
                    dbill,
                    p["billing_currency"],
                    evidence={**ev, "fx_auth": a["fx_rate"], "fx_presentacion": rate},
                    **refs,
                )
                return "fx"
        self.add_exc(
            "AMOUNT_MISMATCH_UNEXPLAINED",
            "presentment",
            p["presentment_id"],
            p["presentment_date"],
            dbill,
            p["billing_currency"],
            evidence=ev,
            **refs,
        )
        return "unexplained"

    # ------------------------------------------------------------------ E5-S3 presentment ↔ settlement
    def reconcile_batches(self):
        A = _d(self.as_of)
        agg = {}
        for p in self.pres:
            b = agg.setdefault(
                p["batch_id"],
                {
                    "batch_id": p["batch_id"],
                    "currency": p["billing_currency"],
                    "presentment_date": str(p["presentment_date"]),
                    "count": 0,
                    "gross": 0,
                    "fees": 0,
                },
            )
            b["count"] += 1
            b["gross"] += p["billing_amount_minor"]
            b["fees"] += p["interchange_fee_minor"]
        sett = {s["batch_id"]: s for s in self.sett}
        usdc = defaultdict(list)
        for u in self.usdc:
            usdc[u["batch_id"]].append(u)
        out = []
        for bid, b in sorted(agg.items()):
            expected_net = b["gross"] - b["fees"]
            s = sett.get(bid)
            row = {
                "batch_id": bid,
                "currency": b["currency"],
                "presentment_date": b["presentment_date"],
                "expected_count": b["count"],
                "expected_gross_minor": b["gross"],
                "expected_fees_minor": b["fees"],
                "expected_net_minor": expected_net,
                "reported_net_minor": None,
                "rail": None,
                "usdc_units": None,
                "usdc_status": None,  # on-chain status, separate from the fiat/CSV batch status
                "status": "PENDING_SETTLEMENT",
            }
            settle_due = _d(b["presentment_date"]) + timedelta(days=1)
            if s is None:
                if A > settle_due:
                    self.add_exc(
                        "SETTLEMENT_MISSING",
                        "batch",
                        bid,
                        A,
                        expected_net,
                        b["currency"],
                        evidence=row,
                        batch_id=bid,
                    )
                    row["status"] = "EXCEPTION_SETTLEMENT_MISSING"
                out.append(row)
                continue
            row["reported_net_minor"], row["rail"] = s["net_minor"], s["rail"]
            diff = s["net_minor"] - expected_net
            if diff < 0:
                self.add_exc(
                    "SETTLEMENT_SHORT",
                    "batch",
                    bid,
                    s["settlement_date"],
                    -diff,
                    b["currency"],
                    evidence={**row, "reportado_gross": s["gross_minor"], "reportado_fees": s["fees_minor"]},
                    batch_id=bid,
                )
                row["status"] = "EXCEPTION_SETTLEMENT_SHORT"
            elif diff > 0:
                self.add_exc(
                    "SETTLEMENT_OVER",
                    "batch",
                    bid,
                    s["settlement_date"],
                    diff,
                    b["currency"],
                    evidence=row,
                    batch_id=bid,
                )
                row["status"] = "EXCEPTION_SETTLEMENT_OVER"
            else:
                row["status"] = "SETTLED"
            if s["rail"] == "usdc":
                txs = usdc.get(bid, [])
                expected_units = s["net_minor"] * 10**4
                if not txs:
                    if (A - _d(s["settlement_date"])).days > USDC_CONFIRMATION_TOLERANCE_DAYS:
                        self.add_exc(
                            "USDC_MISSING",
                            "batch",
                            bid,
                            _d(s["settlement_date"]) + timedelta(days=USDC_CONFIRMATION_TOLERANCE_DAYS + 1),
                            s["net_minor"],
                            "USD",
                            evidence={**row, "tolerancia_dias": USDC_CONFIRMATION_TOLERANCE_DAYS},
                            batch_id=bid,
                        )
                        row["status"] = "EXCEPTION_USDC_MISSING"
                        row["usdc_status"] = "EXCEPTION_USDC_MISSING"
                    else:
                        row["usdc_status"] = "AWAITING_USDC_CONFIRMATION"
                        if row["status"] == "SETTLED":
                            row["status"] = "AWAITING_USDC_CONFIRMATION"
                else:
                    units = sum(t["amount_units"] for t in txs)
                    row["usdc_units"] = units
                    row["usdc_status"] = (
                        "CONFIRMED" if units == expected_units else "EXCEPTION_USDC_AMOUNT_DIFF"
                    )
                    if units != expected_units:
                        self.add_exc(
                            "USDC_AMOUNT_DIFF",
                            "batch",
                            bid,
                            txs[0]["block_date"],
                            abs(expected_units - units) // 10**4 or 1,
                            "USD",
                            evidence={**row, "esperado_units": expected_units, "tx_hash": txs[0]["tx_hash"]},
                            batch_id=bid,
                        )
                        row["status"] = "EXCEPTION_USDC_AMOUNT_DIFF"
            out.append(row)
        self.batch_status = {r["batch_id"]: r["status"] for r in out}
        return out

    # ------------------------------------------------------------------ states per transaction
    def transaction_states(self):
        A = _d(self.as_of)
        open_exc_by_pres = defaultdict(list)
        late_inc = {}
        for e in self.exc.values():
            if e["type"] == "LATE_INCREMENT" and e["status"] == "resolved":
                late_inc[e["presentment_id"]] = json.loads(e["evidence"])["incremento_llego"]
                continue
            if e["presentment_id"]:
                open_exc_by_pres[e["presentment_id"]].append(e["type"])
        out = []
        for t in sorted(self.txns, key=lambda t: t["auth_id"]):
            ad = _d(t["auth_date"])
            sm = TxnStateMachine(t["auth_id"], at=ad.isoformat())
            p = self.matched.get(t["auth_id"]) if t["approved"] else None
            if not t["approved"]:
                sm.to("DECLINED", ad.isoformat())
            elif t["reversed"]:
                sm.to("REVERSED", str(t["reversed_ts"])[:10])
            elif p is None and t["auth_id"] in self.ambiguous_auths:
                # a presentment may be this one's, but the conciliator does not pick: a human does
                sm.to("EXCEPTION_AMBIGUOUS", ad.isoformat())
            elif p is None:
                if (A - ad).days > EXPIRY_DAYS:
                    sm.to("EXPIRED_AUTH", (ad + timedelta(days=EXPIRY_DAYS + 1)).isoformat())
                    self.add_exc(
                        "MISSING_PRESENTMENT",
                        "auth",
                        t["auth_id"],
                        ad + timedelta(days=EXPIRY_DAYS + 1),
                        t["final_billing_amount_minor"],
                        t["billing_currency"],
                        evidence={
                            "auth_date": ad.isoformat(),
                            "expiry_days": EXPIRY_DAYS,
                            "approval_code": t["approval_code"],
                        },
                        auth_id=t["auth_id"],
                        card_id=t["card_id"],
                    )
            else:
                pd = _d(p["presentment_date"])
                lag = (pd - ad).days
                if lag > EXPIRY_DAYS:
                    sm.to("EXPIRED_AUTH", (ad + timedelta(days=EXPIRY_DAYS + 1)).isoformat())
                    sm.to("RESOLVED_LATE_ARRIVAL", pd.isoformat())
                else:
                    sm.to("PRESENTED", pd.isoformat())
                    if p["presentment_id"] in late_inc:  # waited for the increment, then it arrived
                        sm.to("EXCEPTION_LATE_INCREMENT", pd.isoformat())
                        sm.to("RESOLVED_LATE_ARRIVAL", late_inc[p["presentment_id"]])
                if lag > NORMAL_MAX_LAG:
                    resolved = lag > EXPIRY_DAYS
                    self.add_exc(
                        "LATE_PRESENTMENT",
                        "auth",
                        t["auth_id"],
                        pd,
                        0,
                        p["billing_currency"],
                        status="resolved" if resolved else "explained",
                        resolution="RESOLVED_LATE_ARRIVAL" if resolved else None,
                        evidence={
                            "lag_dias": lag,
                            "presentment_id": p["presentment_id"],
                            "excepcion_previa": "MISSING_PRESENTMENT" if resolved else None,
                        },
                        auth_id=t["auth_id"],
                        presentment_id=p["presentment_id"],
                        card_id=t["card_id"],
                    )
                excs = [x for x in open_exc_by_pres.get(p["presentment_id"], [])]
                if excs:
                    sm.to("EXCEPTION_" + excs[0], pd.isoformat())
                elif self.batch_status.get(p["batch_id"]) == "SETTLED":
                    sm.to("SETTLED", str(pd + timedelta(days=1)))
                elif str(self.batch_status.get(p["batch_id"], "")).startswith("EXCEPTION_"):
                    sm.to(
                        "EXCEPTION_" + self.batch_status[p["batch_id"]].removeprefix("EXCEPTION_"),
                        str(pd + timedelta(days=1)),
                    )
            out.append(
                {
                    "auth_id": t["auth_id"],
                    "card_id": t["card_id"],
                    "auth_date": ad.isoformat(),
                    "billing_currency": t["billing_currency"],
                    "billing_amount_minor": t["final_billing_amount_minor"],
                    "state": sm.state,
                    "presentment_id": p["presentment_id"] if p else None,
                    "batch_id": p["batch_id"] if p else None,
                    "history": json.dumps(sm.history),
                    "as_of": self.as_of,
                }
            )
        return out

    # ------------------------------------------------------------------ other exception sources
    def reversals_without_auth(self):
        for r in self.revs:
            if not r["has_auth"]:
                self.add_exc(
                    "REVERSAL_WITHOUT_AUTH",
                    "event",
                    r["event_id"],
                    r["reversal_date"],
                    r["reversal_amount_minor"],
                    r["currency"],
                    evidence={"auth_id_referenciado": r["auth_id"], "reason": r["reason"]},
                    auth_id=r["auth_id"],
                )

    def ingest_exceptions(self):
        """Cross-region duplicates (dedupe log) and drift (DLQ): the ingest detects them."""
        A = self.as_of
        dd = self.paths.bronze / "_dedupe"
        files = [p for p in dd.glob("date=*/data.parquet") if p.parent.name.split("=")[1] <= A]
        if files:
            rows = duckdb.sql(f"select * from read_parquet({[str(f) for f in files]})").fetchall()
            for eid, region, kept, etype, day in rows:
                self.add_exc(
                    "CROSS_REGION_DUPLICATE_EVENT",
                    "event",
                    eid,
                    day,
                    status="resolved",
                    resolution="RESOLVED_DEDUPED",
                    evidence={"region_descartada": region, "region_conservada": kept, "event_type": etype},
                )
        for f in sorted(self.paths.dlq.glob("date=*/events.jsonl")):
            day = f.parent.name.split("=")[1]
            if day > A:
                continue
            for line in f.read_text().splitlines():
                d = json.loads(line)
                if d["reason"] == "schema_drift_incompatible":
                    rec = d["record"]
                    self.add_exc(
                        "SCHEMA_DRIFT",
                        "event",
                        rec["event_id"],
                        day,
                        evidence={
                            "contract": d["contract"],
                            "version": d["version"],
                            "errores": d["errors"][:3],
                        },
                        card_id=rec.get("card_id"),
                    )

    def run(self) -> ReconResult:
        matches = self.match_presentments()
        batches = self.reconcile_batches()
        txns = self.transaction_states()
        self.reversals_without_auth()
        self.ingest_exceptions()
        excs = sorted(self.exc.values(), key=lambda e: (-e["amount_at_risk_usd_minor"], e["exception_id"]))
        return ReconResult(excs, txns, matches, batches, self.as_of)


TXN_SCHEMA = pa.schema(
    [
        ("auth_id", pa.string()),
        ("card_id", pa.string()),
        ("auth_date", pa.string()),
        ("billing_currency", pa.string()),
        ("billing_amount_minor", pa.int64()),
        ("state", pa.string()),
        ("presentment_id", pa.string()),
        ("batch_id", pa.string()),
        ("history", pa.string()),
        ("as_of", pa.string()),
    ]
)
MATCH_SCHEMA = pa.schema(
    [
        ("presentment_id", pa.string()),
        ("auth_id", pa.string()),
        ("rule", pa.string()),
        ("score", pa.float64()),
        ("outcome", pa.string()),
    ]
)
BATCH_SCHEMA = pa.schema(
    [
        ("batch_id", pa.string()),
        ("currency", pa.string()),
        ("presentment_date", pa.string()),
        ("expected_count", pa.int64()),
        ("expected_gross_minor", pa.int64()),
        ("expected_fees_minor", pa.int64()),
        ("expected_net_minor", pa.int64()),
        ("reported_net_minor", pa.int64()),
        ("rail", pa.string()),
        ("usdc_units", pa.int64()),
        ("usdc_status", pa.string()),
        ("status", pa.string()),
    ]
)


def write(paths: Paths, res: ReconResult) -> dict:
    """Explicit schemas: a day without settlements must not turn money columns into type NULL."""
    out = paths.lake / "recon"
    out.mkdir(parents=True, exist_ok=True)
    for name, rows, schema in (
        ("recon_exceptions", res.exceptions, EXC_SCHEMA),
        ("recon_transactions", res.transactions, TXN_SCHEMA),
        ("recon_matches", res.matches, MATCH_SCHEMA),
        ("recon_batches", res.batches, BATCH_SCHEMA),
    ):
        tbl = pa.Table.from_pylist([{f.name: r.get(f.name) for f in schema} for r in rows], schema=schema)
        pq.write_table(tbl, out / f"{name}.parquet")
    return {
        "recon.exceptions": len(res.exceptions),
        "recon.transactions": len(res.transactions),
        "recon.matches": len(res.matches),
        "recon.batches": len(res.batches),
    }


def report_md(res: ReconResult) -> str:
    from collections import Counter

    st = Counter(t["state"] for t in res.transactions)
    by_type = defaultdict(lambda: [0, 0, 0])
    for e in res.exceptions:
        by_type[e["type"]][0] += 1
        by_type[e["type"]][1] += e["status"] == "open"
        by_type[e["type"]][2] += e["amount_at_risk_usd_minor"] if e["status"] == "open" else 0
    rules = Counter(m["rule"].split(":")[0] for m in res.matches)
    pend = [e for e in res.exceptions if e["proposal_status"] == "pendiente_humano"]
    lines = [
        f"# Reporte de conciliación — corte {res.as_of}",
        "",
        "Datos sintéticos. Ninguna acción monetaria se ejecutó: las propuestas quedan en `pendiente_humano`.",
        "",
        "## Estados de transacción",
        "",
        "| estado | n |",
        "|---|---|",
    ]
    lines += [f"| {k} | {v} |" for k, v in sorted(st.items())]
    lines += ["", "## Matching", "", "| regla | n |", "|---|---|"]
    lines += [f"| {k} | {v} |" for k, v in sorted(rules.items())]
    lines += [
        "",
        "## Excepciones",
        "",
        "| tipo | total | abiertas | monto en riesgo abierto (USD) |",
        "|---|---|---|---|",
    ]
    lines += [f"| {k} | {v[0]} | {v[1]} | {v[2] / 100:,.2f} |" for k, v in sorted(by_type.items())]
    lines += [
        "",
        f"## Top 10 por monto en riesgo ({len(pend)} propuestas en pendiente_humano)",
        "",
        "| excepción | tipo | entidad | USD | antigüedad (d) | acción sugerida |",
        "|---|---|---|---|---|---|",
    ]
    lines += [
        f"| {e['exception_id']} | {e['type']} | {e['entity_id'][:12]} | {e['amount_at_risk_usd_minor'] / 100:,.2f}"
        f" | {e['age_days']} | {e['suggested_action']} |"
        for e in pend[:10]
    ]
    return "\n".join(lines) + "\n"


def reconcile(paths: Paths, as_of: str | None = None, report_dir: Path | None = None) -> dict:
    res = Reconciler(paths, as_of).run()
    counts = write(paths, res)
    if report_dir:
        report_dir.mkdir(parents=True, exist_ok=True)
        (report_dir / "recon_report.md").write_text(report_md(res))
    return counts
