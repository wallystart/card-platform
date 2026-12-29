"""CLI del ledger para los subagentes de construcción (Claude Code). Escriben en el mismo state/agents.db.

uso:
  python scripts/ledger.py log --agent forja-builder --story E5-S2 --kind build --status done \
      --artifact file:src/cardplat/recon/engine.py --artifact test:test_e5_s2_ac1_match_con_regla_y_score
  python scripts/ledger.py heartbeat --agent juez-verifier --state trabajando
"""

from __future__ import annotations

import argparse
import hashlib
import json
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO / "src"))

from cardplat.agents.ledger import Ledger  # noqa: E402
from cardplat.core.paths import get_paths  # noqa: E402

BUILD_CARDS = {
    "forja-builder": ("constructor_codigo", "Implementa historias del backlog: spec → tests → código"),
    "lupa-tester": ("constructor_tests", "Escribe tests por AC y casos borde"),
    "juez-verifier": ("constructor_verificacion", "Corre make verify y reporta PASS/FAIL con evidencia"),
}


def parse_artifact(spec: str) -> dict:
    kind, ref = spec.split(":", 1)
    a = {"kind": kind, "ref": ref}
    if kind == "file":
        p = REPO / ref
        if p.exists():
            a["sha256"] = hashlib.sha256(p.read_bytes()).hexdigest()
    return a


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--home", default=None)
    sub = ap.add_subparsers(dest="cmd", required=True)
    lg = sub.add_parser("log")
    lg.add_argument("--agent", required=True)
    lg.add_argument("--story", required=True)
    lg.add_argument("--kind", default="build")
    lg.add_argument("--status", default="done", choices=["done", "failed", "blocked", "pendiente_humano"])
    lg.add_argument("--artifact", action="append", default=[])
    lg.add_argument("--note", default="")
    hb = sub.add_parser("heartbeat")
    hb.add_argument("--agent", required=True)
    hb.add_argument("--state", default="trabajando")
    a = ap.parse_args(argv)
    paths = get_paths(a.home).ensure()
    led = Ledger(paths.state / "agents.db")
    role, desc = BUILD_CARDS.get(a.agent, ("constructor", "subagente de construcción"))
    led.register(
        {
            "name": a.agent,
            "role": role,
            "description": desc,
            "origin": "construccion",
            "allowed_tools": ["claude-code"],
            "limits": {"never": ["mergear sin Juez"]},
        }
    )
    if a.cmd == "heartbeat":
        led.heartbeat(a.agent, a.state)
    else:
        tid = led.publish(
            a.agent, role, a.kind, {"note": a.note}, run_id="build", story=a.story, origin="construccion"
        )
        led.db.execute(
            "update tasks set agent=?, status='running', started_at=created_at where task_id=?",
            (a.agent, tid),
        )
        led.finish(tid, a.status, [parse_artifact(x) for x in a.artifact], {"note": a.note})
        led.heartbeat(a.agent, "ocioso", tid)
        print(json.dumps({"task_id": tid, "status": a.status}))
    led.close()
    return 0


if __name__ == "__main__":
    sys.exit(main())
