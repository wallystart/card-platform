"""One step of the daily agentic run, for one business day (E10-S2).

An orchestrator (Airflow) calls one step per task instead of `make day`. Each step publishes a task to the agent
that owns it and that agent runs it, so the ledger records the same work as `make day`. Exit code: 0 when the task
ends `done` or `pendiente_humano` (a human decides, the pipeline goes on), 1 when it fails or the Juez says FAIL.

    python -m cardplat.agents.step --day 2026-12-03 --step recon --run-id airflow-manual
"""

from __future__ import annotations

import json
import sys
from datetime import date, timedelta

from cardplat.agents.ledger import Ledger
from cardplat.agents.runtime import load_cards, next_day_9am
from cardplat.agents.team import TEAM
from cardplat.core.paths import Paths, get_paths

STORY = "E10-S2"
# step -> (role, kind) of the agent that runs it. dbt_<domain> steps are added from domains/*.yaml.
STEPS = {
    "ingest": ("ingeniero_datos", "ingest"),
    "dbt_silver": ("ingeniero_datos", "dbt_silver"),
    "quality": ("calidad", "review"),
    "recon": ("conciliador", "reconcile"),
    "dbt_gold": ("ingeniero_datos", "dbt_gold"),
    "catalog": ("catalogador", "catalog"),
    "summary": ("analista", "summary"),
    "verify": ("verificador", "verify"),
}


def horizon_end(paths: Paths) -> str:
    cfg = json.loads((paths.landing / "reference" / "synth_config.json").read_text())
    return (date.fromisoformat(cfg["start"]) + timedelta(days=cfg["horizon"] - 1)).isoformat()


def _payload(step: str, day: str, run_id: str, paths: Paths, attempt: int, first: bool) -> dict:
    if step == "ingest":
        return {"day": day, "run_id": run_id, "snapshots": first}
    if step == "recon":
        return {"as_of": day}
    if step == "verify":
        return {"day": day, "run_id": run_id, "attempt": attempt, "full": day == horizon_end(paths)}
    if step.startswith("dbt_") and step not in STEPS:
        return {"day": day, "select": step.removeprefix("dbt_")}
    return {"day": day}


def run_step(paths: Paths, step: str, day: str, run_id: str, attempt: int = 1) -> dict:
    if step in STEPS:
        role, kind = STEPS[step]
    elif step.startswith("dbt_"):
        role, kind = "ingeniero_datos", "dbt_domain"
    else:
        raise ValueError(f"unknown step: {step}")
    led = Ledger(paths.state / "agents.db")
    try:
        cards = load_cards()
        for card in cards.values():
            led.register(card)
        agents = {r: cls(led, paths, cards[r]) for r, cls in TEAM.items()}
        first = step == "ingest" and not (paths.state / "ingest_watermark.json").exists()
        tasks = []
        if first:  # the first day also resolves the playbooks, as Atlas plans it
            tasks.append(led.publish("Airflow", "playbooks", "resolve", {"days": 7}, run_id, story=STORY))
            agents["playbooks"].step()
        payload = _payload(step, day, run_id, paths, attempt, first)
        tid = led.publish("Airflow", role, kind, payload, run_id, story=STORY, attempt=attempt)
        agents[role].step()
        tasks.append(tid)
        rows = [led.task(t) for t in tasks]
        result = json.loads(rows[-1]["result"] or "{}")
        ok = all(r["status"] in ("done", "pendiente_humano") for r in rows)
        if step == "verify":
            ok = ok and result.get("verdict") == "PASS"
            for card in cards.values():
                led.schedule(card["name"], next_day_9am(day), f"corrida diaria {day}+1")
        return {
            "step": step,
            "day": day,
            "run_id": run_id,
            "ok": ok,
            "tasks": [{"task_id": r["task_id"], "agent": r["agent"], "status": r["status"]} for r in rows],
            "result": result,
        }
    finally:
        led.close()


def main(argv=None) -> int:
    import argparse

    ap = argparse.ArgumentParser(prog="step")
    ap.add_argument("--home", default=None)
    ap.add_argument("--day", required=True)
    ap.add_argument("--step", required=True)
    ap.add_argument("--run-id", required=True)
    ap.add_argument("--attempt", type=int, default=1)
    a = ap.parse_args(argv)
    r = run_step(get_paths(a.home).ensure(), a.step, a.day, a.run_id, a.attempt)
    print(json.dumps(r, ensure_ascii=False, default=str))
    return 0 if r["ok"] else 1


if __name__ == "__main__":
    sys.exit(main())
