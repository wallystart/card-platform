"""PAN de PRUEBA (BIN de test 400000). Solo existen en landing/network/; se tokenizan antes de bronze."""

from __future__ import annotations

import random
import re

TEST_BIN = "400000"
# Formatos reales de PAN: 13-19 dígitos seguidos, grupos de 4 con un mismo separador (4-4-4-1..7) o Amex 4-6-5.
# No matchea dentro de hashes hex, ni en la parte decimal de un float, ni fechas encadenadas (2026-12-04 2026-...).
PAN_RE = re.compile(
    r"(?<![0-9A-Za-z.])(?:\d{13,19}|\d{4}([ -])\d{4}\1\d{4}\1\d{1,7}|\d{4}([ -])\d{6}\2\d{5})(?![0-9A-Za-z])"
)


def luhn_ok(num: str) -> bool:
    digits = [int(c) for c in num if c.isdigit()]
    if len(digits) < 13:
        return False
    total = 0
    for i, d in enumerate(reversed(digits)):
        if i % 2 == 1:
            d *= 2
            if d > 9:
                d -= 9
        total += d
    return total % 10 == 0


def luhn_check_digit(partial: str) -> str:
    for d in "0123456789":
        if luhn_ok(partial + d):
            return d
    raise AssertionError


def make_pan(rng: random.Random) -> str:
    body = TEST_BIN + "".join(str(rng.randint(0, 9)) for _ in range(9))
    return body + luhn_check_digit(body)


UUID_RE = re.compile(r"[0-9a-fA-F]{8}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{12}")


def find_pans(text: str) -> list[str]:
    """Secuencias de 13-19 dígitos (con espacios/guiones opcionales) que pasan Luhn.

    Antes se quitan los UUID: un UUID con grupos solo numéricos, unido por guiones, puede pasar Luhn por azar.
    """
    out = []
    text = UUID_RE.sub(" ", text)
    for m in PAN_RE.finditer(text):
        raw = re.sub(r"[ -]", "", m.group(0))
        if 13 <= len(raw) <= 19 and luhn_ok(raw):
            out.append(raw)
    return out
