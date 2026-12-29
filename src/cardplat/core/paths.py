"""Project paths. All configurable with CARDPLAT_HOME, so the project can run in a temporary directory (V4)."""

from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path

REPO = Path(__file__).resolve().parents[3]


@dataclass(frozen=True)
class Paths:
    home: Path

    @property
    def lake(self) -> Path:
        return self.home / "lake"

    @property
    def landing(self) -> Path:
        return self.lake / "landing"

    @property
    def bronze(self) -> Path:
        return self.lake / "bronze"

    @property
    def silver(self) -> Path:
        return self.lake / "silver"

    @property
    def gold(self) -> Path:
        return self.lake / "gold"

    @property
    def truth(self) -> Path:
        return self.lake / "_truth"

    @property
    def dlq(self) -> Path:
        return self.lake / "_dlq"

    @property
    def state(self) -> Path:
        return self.home / "state"

    @property
    def runs(self) -> Path:
        return self.home / "runs"

    @property
    def warehouse(self) -> Path:
        return self.state / "warehouse.duckdb"

    def ensure(self) -> Paths:
        for p in (
            self.landing,
            self.bronze,
            self.silver,
            self.gold,
            self.truth,
            self.dlq,
            self.state,
            self.runs,
        ):
            p.mkdir(parents=True, exist_ok=True)
        return self


def get_paths(home: str | Path | None = None) -> Paths:
    h = Path(home) if home else Path(os.environ.get("CARDPLAT_HOME", REPO))
    return Paths(h.resolve())


def relativize(text: str, *homes: Path) -> str:
    """Report text with paths relative to the repo or to CARDPLAT_HOME: reports in git carry no machine paths."""
    roots = sorted(
        {str(p.resolve()) for p in (REPO, *homes)} | {str(p) for p in (REPO, *homes)}, key=len, reverse=True
    )
    for root in roots:
        text = text.replace(root.rstrip("/") + "/", "")
    return text
