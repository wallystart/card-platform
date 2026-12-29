"""Próximo día de negocio a procesar (para la corrida programada). Imprime la fecha o 'DONE' si terminó el horizonte."""

from __future__ import annotations

import json
import sys
from datetime import date, timedelta

from cardplat.core.paths import get_paths


def next_day(home=None) -> str:
    p = get_paths(home)
    cfg = json.loads((p.landing / "reference" / "synth_config.json").read_text())
    end = date.fromisoformat(cfg["start"]) + timedelta(days=cfg["horizon"] - 1)
    wm = p.state / "ingest_watermark.json"
    if not wm.exists():
        return cfg["start"]
    nxt = date.fromisoformat(json.loads(wm.read_text())["last_day"]) + timedelta(days=1)
    return nxt.isoformat() if nxt <= end else "DONE"


if __name__ == "__main__":
    print(next_day(sys.argv[1] if len(sys.argv) > 1 else None))
