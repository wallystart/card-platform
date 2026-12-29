"""TEST PANs (test BIN 400000). They exist only in landing/network/ and are tokenized before bronze."""

from __future__ import annotations

import random
import re

TEST_BIN = "400000"
# Real PAN formats: 13-19 contiguous digits, groups of 4 with one separator (4-4-4-1..7), or Amex 4-6-5.
# It does not match inside hex hashes, in the decimal part of a float, or in chained dates (2026-12-04 2026-...).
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
    """Sequences of 13-19 digits (with optional spaces/dashes) that pass Luhn.

    UUIDs are removed first: a UUID with numeric-only groups joined by dashes can pass Luhn by chance.
    """
    out = []
    text = UUID_RE.sub(" ", text)
    for m in PAN_RE.finditer(text):
        raw = re.sub(r"[ -]", "", m.group(0))
        if 13 <= len(raw) <= 19 and luhn_ok(raw):
            out.append(raw)
    return out
