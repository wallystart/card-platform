"""make day DAY=...: daily agentic run (E8-S6).

Atlas plans → Aduana → Forja (ingest + dbt) → Lupa → Balanza → Mapa → Brújula → Juez.
If the Juez says FAIL, Atlas re-plans (re-runs what failed, at most 2 rounds); if it still fails, it escalates to
pendiente_humano.
"""

from __future__ import annotations

import json
import sys

from cardplat.agents.ledger import Ledger
from cardplat.agents.runtime import load_cards, next_day_9am
from cardplat.agents.team import TEAM
from cardplat.core.manifest import new_run_id
from cardplat.core.paths import Paths, get_paths

MAX_REPLANS = 2


class Atlas:
    name, role = "Atlas", "orquestador"

    def __init__(self, ledger: Ledger, paths: Paths):
        self.ledger, self.paths = ledger, paths
        self.cards = load_cards()
        for card in self.cards.values():
            ledger.register(card)
        self.agents = {role: cls(ledger, paths, self.cards[role]) for role, cls in TEAM.items()}

    def plan(self, day: str, run_id: str, first: bool, full: bool) -> list[tuple[str, str, dict]]:
        steps = [("playbooks", "resolve", {"days": 7})] if first else []
        steps += [
            ("ingeniero_datos", "ingest", {"day": day, "run_id": run_id, "snapshots": first}),
            ("ingeniero_datos", "dbt_silver", {"day": day}),
            ("calidad", "review", {"day": day}),
            ("conciliador", "reconcile", {"as_of": day}),
        ]
        from cardplat.transform import DBT_DIR

        if any((DBT_DIR / "models" / "gold").glob("*.sql")):
            steps.append(("ingeniero_datos", "dbt_gold", {"day": day}))
        steps += [("catalogador", "catalog", {"day": day}), ("analista", "summary", {"day": day})]
        return steps

    def dispatch(self, steps, run_id: str, attempt: int, parent: str) -> dict[str, str]:
        statuses = {}
        for role, kind, payload in steps:
            tid = self.ledger.publish(
                self.name, role, kind, payload, run_id, story="E8-S6", parent=parent, attempt=attempt
            )
            self.agents[role].step()
            statuses[f"{role}:{kind}"] = self.ledger.task(tid)["status"]
            if statuses[f"{role}:{kind}"] == "failed" and kind in ("ingest", "dbt_silver"):
                break  # without the base data there is no point in going on
        return statuses

    def run_day(self, day: str, first: bool = False, full: bool = False) -> dict:
        run_id = new_run_id("day")
        self.ledger.heartbeat(self.name, "trabajando")
        root = self.ledger.publish(
            "humano", self.name.lower(), "run_day", {"day": day}, run_id, story="E8-S6"
        )
        self.ledger.db.execute(
            "update tasks set agent='Atlas', role='orquestador', status='running', started_at=? "
            "where task_id=?",
            (self.ledger.task(root)["created_at"], root),
        )
        steps = self.plan(day, run_id, first, full)
        plan_txt = " → ".join(f"{self.cards[r]['name']}:{k}" for r, k, _ in steps) + " → Juez:verify"
        self.ledger.event(self.name, "plan", root, day=day, plan=plan_txt)
        history = []
        to_run = steps
        verdict = "FAIL"
        for attempt in range(1, MAX_REPLANS + 2):
            statuses = self.dispatch(to_run, run_id, attempt, root)
            jt = self.ledger.publish(
                self.name,
                "verificador",
                "verify",
                {"day": day, "run_id": run_id, "attempt": attempt, "full": full},
                run_id,
                story="E9",
                parent=root,
                attempt=attempt,
            )
            self.agents["verificador"].step()
            jres = json.loads(self.ledger.task(jt)["result"] or "{}")
            verdict = jres.get("verdict", "FAIL")
            history.append({"attempt": attempt, "statuses": statuses, "verdict": verdict})
            failed = [s for s in steps if statuses.get(f"{s[0]}:{s[1]}") == "failed"]
            if verdict == "PASS" and not failed:
                break
            if attempt > MAX_REPLANS:
                break
            self.ledger.event(
                self.name,
                "replan",
                root,
                attempt=attempt,
                juez=jres.get("checks"),
                fallidas=[f"{r}:{k}" for r, k, _ in failed],
            )
            to_run = failed or [s for s in steps if s[0] in ("ingeniero_datos", "conciliador")]
        ok = verdict == "PASS"
        status = "done" if ok else "pendiente_humano"
        arts = [
            {
                "kind": "file",
                "ref": str(
                    (self.paths.runs / "days" / day / f"juez_intento{len(history)}.md").relative_to(
                        self.paths.home
                    )
                ),
            }
        ]
        self.ledger.finish(root, status, arts, {"day": day, "intentos": history, "verdict": verdict})
        if not ok:
            self.ledger.propose(
                self.name,
                root,
                "escalamiento",
                f"day-{day}",
                0,
                f"Juez sigue en FAIL tras {MAX_REPLANS} re-planificaciones el {day}",
            )
        for card in self.cards.values():
            self.ledger.schedule(card["name"], next_day_9am(day), f"corrida diaria {day}+1")
        self.ledger.schedule(self.name, next_day_9am(day), f"corrida diaria {day}+1")
        self.ledger.heartbeat(self.name, "ocioso")
        return {"day": day, "run_id": run_id, "verdict": verdict, "attempts": history}


def run_days(paths: Paths, days: list[str], full_last: bool = True) -> list[dict]:
    led = Ledger(paths.state / "agents.db")
    atlas = Atlas(led, paths)
    out = []
    first_done = (paths.state / "ingest_watermark.json").exists()
    for i, d in enumerate(days):
        out.append(atlas.run_day(d, first=not first_done and i == 0, full=full_last and i == len(days) - 1))
    led.close()
    return out


def main(argv=None) -> int:
    import argparse

    from cardplat.cli import daterange

    ap = argparse.ArgumentParser(prog="day")
    ap.add_argument("--home", default=None)
    ap.add_argument("--day", help="un día (YYYY-MM-DD)")
    ap.add_argument("--start")
    ap.add_argument("--days", type=int)
    ap.add_argument("--full-last", action="store_true")
    a = ap.parse_args(argv)
    paths = get_paths(a.home).ensure()
    if a.day:
        days = [a.day]
    elif a.start:
        days = daterange(a.start, a.days)
    else:  # full horizon: business days + tail of network files
        from cardplat.ingest.bronze import landing_days

        days = landing_days(paths)
    res = run_days(paths, days, a.full_last)
    for r in res:
        print(json.dumps({"day": r["day"], "verdict": r["verdict"], "intentos": len(r["attempts"])}))
    return 0 if all(r["verdict"] == "PASS" for r in res) else 1


if __name__ == "__main__":
    sys.exit(main())
