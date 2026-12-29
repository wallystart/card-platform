"""State machine per transaction (E5-S1). An undeclared transition raises an exception."""

from __future__ import annotations

EXCEPTION_TYPES = [
    "MISSING_PRESENTMENT",
    "ORPHAN_PRESENTMENT",
    "AMOUNT_MISMATCH_TIP",
    "AMOUNT_MISMATCH_FX",
    "AMOUNT_MISMATCH_UNEXPLAINED",
    "DUPLICATE_PRESENTMENT",
    "LATE_PRESENTMENT",
    "REVERSAL_WITHOUT_AUTH",
    "SETTLEMENT_SHORT",
    "SETTLEMENT_OVER",
    "SETTLEMENT_MISSING",
    "USDC_MISSING",
    "USDC_AMOUNT_DIFF",
    "CROSS_REGION_DUPLICATE_EVENT",
    "SCHEMA_DRIFT",
    "AMBIGUOUS",
    "LATE_INCREMENT",
    "INVALID_TRANSITION",
]
RESOLUTIONS = ["RESOLVED_LATE_ARRIVAL", "RESOLVED_DEDUPED", "RESOLVED_HUMAN"]

BASE = {
    "AUTHORIZED": {"PRESENTED", "REVERSED", "EXPIRED_AUTH", "DECLINED"},
    "PRESENTED": {"SETTLED"},
    "EXPIRED_AUTH": {"RESOLVED_LATE_ARRIVAL"},
    "RESOLVED_LATE_ARRIVAL": {"SETTLED"},
    "SETTLED": set(),
    "REVERSED": set(),
    "DECLINED": set(),
}


class InvalidTransition(Exception):
    def __init__(self, current: str, new: str):
        super().__init__(f"transición inválida {current} → {new}")
        self.current, self.new = current, new


def allowed(current: str, new: str) -> bool:
    if current.startswith("EXCEPTION_"):
        return new.startswith("RESOLVED_") or new == "SETTLED"
    if new.startswith("EXCEPTION_"):
        return (
            current in ("AUTHORIZED", "PRESENTED", "RESOLVED_LATE_ARRIVAL", "SETTLED")
            and new.removeprefix("EXCEPTION_") in EXCEPTION_TYPES
        )
    return new in BASE.get(current, set())


class TxnStateMachine:
    def __init__(self, auth_id: str, start: str = "AUTHORIZED", at: str | None = None):
        self.auth_id = auth_id
        self.state = start
        self.history: list[tuple[str, str | None]] = [(start, at)]

    def to(self, new: str, at: str | None = None) -> TxnStateMachine:
        if not allowed(self.state, new):
            raise InvalidTransition(self.state, new)
        self.state = new
        self.history.append((new, at))
        return self
