"""Airflow callbacks -> agent ledger (E10-S2).

Each task callback writes an event in state/agents.db. Airflow calls the failure callback only after the last
retry (retries go to the retry callback), so a failure escalates to `pendiente_humano` (a proposal for a human),
as Atlas does after its last re-plan. Called by the generated DAG:

    python -m cardplat.agents.airflow_ledger --state failed --dag-id cardplat_daily --run-id R --task-id recon \
        --day 2026-12-03 --try-number 3 --max-tries 3
"""

from __future__ import annotations

import json
import sys

from cardplat.agents.ledger import Ledger
from cardplat.core.paths import Paths, get_paths

AGENT = "Airflow"
CARD = {
    "name": AGENT,
    "role": "orquestador_externo",
    "description": "Scheduler: runs one agent step per task for one business day; never writes data",
    "origin": "operacion",
    "allowed_tools": ["cardplat.agents.step"],
    "limits": {"never": ["decidir plata", "editar datos"]},
}


def record(
    paths: Paths,
    state: str,
    dag_id: str,
    run_id: str,
    task_id: str,
    day: str,
    try_number: int,
    max_tries: int,
) -> dict:
    led = Ledger(paths.state / "agents.db")
    try:
        led.register(CARD)
        final = state == "failed"
        led.event(
            AGENT,
            f"airflow.{state}",
            None,
            level="error" if state == "failed" else "warn" if state == "retry" else "info",
            dag_id=dag_id,
            run_id=run_id,
            task=task_id,
            day=day,
            try_number=try_number,
            max_tries=max_tries,
        )
        led.heartbeat(AGENT, "ocioso")
        proposal = None
        if final:
            proposal = led.propose(
                AGENT,
                None,
                "escalamiento",
                f"airflow-{day}-{task_id}",
                0,
                f"Airflow: {task_id} falló el {day} tras {max_tries} intentos ({dag_id} {run_id})",
            )
        return {"state": state, "final": final, "proposal": proposal}
    finally:
        led.close()


def main(argv=None) -> int:
    import argparse

    ap = argparse.ArgumentParser(prog="airflow_ledger")
    ap.add_argument("--home", default=None)
    ap.add_argument("--state", required=True, choices=["success", "retry", "failed"])
    ap.add_argument("--dag-id", required=True)
    ap.add_argument("--run-id", required=True)
    ap.add_argument("--task-id", required=True)
    ap.add_argument("--day", required=True)
    ap.add_argument("--try-number", type=int, default=1)
    ap.add_argument("--max-tries", type=int, default=1)
    a = ap.parse_args(argv)
    r = record(
        get_paths(a.home).ensure(),
        a.state,
        a.dag_id,
        a.run_id,
        a.task_id,
        a.day,
        a.try_number,
        a.max_tries,
    )
    print(json.dumps(r))
    return 0


if __name__ == "__main__":
    sys.exit(main())
