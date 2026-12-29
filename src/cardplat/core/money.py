"""Dinero en enteros (unidad mínima) + ISO 4217. Nunca floats para montos."""

from __future__ import annotations

EXPONENT = {"ARS": 2, "MXN": 2, "COP": 2, "BRL": 2, "CLP": 0, "PEN": 2, "USD": 2}
USDC_DECIMALS = 6


def to_minor(units: float, currency: str) -> int:
    return int(round(units * 10 ** EXPONENT[currency]))


def from_minor(minor: int, currency: str) -> float:
    return minor / 10 ** EXPONENT[currency]


def convert_minor(
    amount_minor: int, from_ccy: str, to_ccy: str, rate_from_per_usd: float, rate_to_per_usd: float
) -> tuple[int, float]:
    """Convierte vía USD. Devuelve (monto en unidad mínima destino, tasa destino/origen aplicada)."""
    if from_ccy == to_ccy:
        return amount_minor, 1.0
    rate = rate_to_per_usd / rate_from_per_usd
    units = from_minor(amount_minor, from_ccy) * rate
    return to_minor(units, to_ccy), round(rate, 10)


def usd_cents_to_usdc_units(cents: int) -> int:
    return cents * 10 ** (USDC_DECIMALS - EXPONENT["USD"])
