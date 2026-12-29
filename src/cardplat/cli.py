"""Single entry point: python -m cardplat.cli <command>. The Makefile calls it."""

from __future__ import annotations

import argparse
import json
import sys
from datetime import date, timedelta

from cardplat.core.log import get_logger, log
from cardplat.core.manifest import RunManifest, new_run_id
from cardplat.core.paths import get_paths

logger = get_logger("cardplat.cli")

DEFAULTS = {"seed": 42, "start": "2026-12-01", "days": 7, "users": 2000}


def _pipeline(m: RunManifest, paths, args) -> None:
    """Stages of the full pipeline. Each epic adds its own."""
    from cardplat import pipeline

    pipeline.run_all(m, paths, args)


def cmd_run(args) -> int:
    paths = get_paths(args.home).ensure()
    m = RunManifest(
        run_id=args.run_id or new_run_id(),
        seed=args.seed,
        business_date=args.start,
        params={
            "days": args.days,
            "users": args.users,
            "start": args.start,
            "scale": args.scale,
            "scenario": args.scenario,
        },
    )
    log(logger, "run.start", run_id=m.run_id, seed=m.seed)
    try:
        _pipeline(m, paths, args)
        m.result = "ok" if m.result == "running" else m.result
    except Exception as e:  # the manifest is written anyway
        m.result = "failed"
        m.extra["error"] = repr(e)
        log(logger, "run.failed", run_id=m.run_id, error=repr(e))
        raise
    finally:
        p = m.write(paths.runs)
        log(logger, "run.end", run_id=m.run_id, result=m.result, manifest=str(p))
    print(json.dumps({"run_id": m.run_id, "result": m.result, "row_counts": m.row_counts}))
    return 0 if m.result == "ok" else 1


def cmd_replay(args) -> int:
    from cardplat.replay import replay

    m = replay(get_paths(args.home), args.day)
    print(json.dumps({"run_id": m.run_id, "result": m.result, **m.extra}, default=str))
    return 0 if m.result == "ok" else 1


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(prog="cardplat")
    ap.add_argument("--home", default=None, help="raíz de datos (default: repo o $CARDPLAT_HOME)")
    sub = ap.add_subparsers(dest="cmd", required=True)

    r = sub.add_parser("run", help="genera + ingesta + transforma + concilia")
    r.add_argument("--seed", type=int, default=DEFAULTS["seed"])
    r.add_argument("--start", default=DEFAULTS["start"])
    r.add_argument("--days", type=int, default=DEFAULTS["days"])
    r.add_argument("--users", type=int, default=DEFAULTS["users"])
    r.add_argument("--scale", default="small", choices=["small", "big"])
    r.add_argument("--scenario", default="base")
    r.add_argument(
        "--ops-inputs", default=None, help="home de donde copiar acciones de operadores (console.jsonl)"
    )
    r.add_argument("--run-id", default=None)
    r.set_defaults(fn=cmd_run)

    rp = sub.add_parser("replay", help="reprocesa un día sin duplicar y compara totales")
    rp.add_argument("--day", required=True)
    rp.set_defaults(fn=cmd_replay)

    args = ap.parse_args(argv)
    if getattr(args, "scale", None) == "big":
        args.users = max(args.users, 50000)
        args.days = max(args.days, 30)
    return args.fn(args)


def daterange(start: str, days: int):
    d0 = date.fromisoformat(start)
    return [(d0 + timedelta(days=i)).isoformat() for i in range(days)]


if __name__ == "__main__":
    sys.exit(main())
