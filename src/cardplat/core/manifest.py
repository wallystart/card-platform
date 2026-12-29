"""Manifiesto de corrida: runs/<run_id>/manifest.json."""

from __future__ import annotations

import json
import subprocess
import time
from contextlib import contextmanager
from dataclasses import asdict, dataclass, field
from datetime import UTC, datetime
from pathlib import Path

from cardplat.core.paths import REPO


def git_sha() -> str:
    try:
        return subprocess.check_output(["git", "rev-parse", "--short", "HEAD"], cwd=REPO, text=True).strip()
    except Exception:
        return "unknown"


@dataclass
class RunManifest:
    run_id: str
    seed: int
    business_date: str
    params: dict
    git_sha: str = field(default_factory=git_sha)
    started_at: str = field(default_factory=lambda: datetime.now(UTC).isoformat(timespec="seconds"))
    stages: dict = field(default_factory=dict)  # stage -> {"seconds": float, "status": str}
    row_counts: dict = field(default_factory=dict)  # table -> int
    extra: dict = field(default_factory=dict)
    result: str = "running"

    @contextmanager
    def stage(self, name: str):
        t0 = time.perf_counter()
        try:
            yield
            self.stages[name] = {"seconds": round(time.perf_counter() - t0, 3), "status": "ok"}
        except Exception as e:
            self.stages[name] = {"seconds": round(time.perf_counter() - t0, 3), "status": f"error: {e}"}
            self.result = "failed"
            raise

    def write(self, runs_dir: Path) -> Path:
        d = runs_dir / self.run_id
        d.mkdir(parents=True, exist_ok=True)
        p = d / "manifest.json"
        p.write_text(json.dumps(asdict(self), indent=2, ensure_ascii=False, sort_keys=True))
        return p


def new_run_id(prefix: str = "run") -> str:
    return f"{prefix}-{datetime.now(UTC).strftime('%Y%m%dT%H%M%S%f')}"
