"""Corre dbt (dbt-duckdb) sobre el CARDPLAT_HOME indicado."""

from __future__ import annotations

import json
import os
from pathlib import Path

from cardplat.core.paths import REPO, Paths

DBT_DIR = REPO / "dbt"


def run_dbt(paths: Paths, args: list[str]) -> dict:
    from dbt.cli.main import dbtRunner

    os.environ["CARDPLAT_HOME"] = str(paths.home)
    target = paths.state / "dbt_target"
    res = dbtRunner().invoke(
        [
            *args,
            "--project-dir",
            str(DBT_DIR),
            "--profiles-dir",
            str(DBT_DIR),
            "--target-path",
            str(target),
            "--log-path",
            str(paths.state / "dbt_logs"),
            "--quiet",
        ]
    )
    results = []
    if res.result is not None and hasattr(res.result, "results"):
        for r in res.result.results:
            results.append(
                {
                    "name": r.node.name,
                    "type": r.node.resource_type,
                    "status": str(r.status),
                    "failures": getattr(r, "failures", None),
                }
            )
    out = {"success": bool(res.success), "results": results}
    (paths.state / f"dbt_{args[0]}_last.json").write_text(json.dumps(out, indent=2, default=str))
    rr = target / "run_results.json"
    if rr.exists() and "--select" in args:  # conservar resultados por capa (la confianza usa silver + gold)
        sel = args[args.index("--select") + 1]
        (paths.state / f"dbt_run_results_{sel}.json").write_text(rr.read_text())
        (paths.state / f"dbt_build_{sel}.json").write_text(json.dumps(out, indent=2, default=str))
    return out


def build(paths: Paths, select: str) -> dict:
    (paths.lake / "silver").mkdir(parents=True, exist_ok=True)
    (paths.lake / "gold").mkdir(parents=True, exist_ok=True)
    return run_dbt(paths, ["build", "--select", select])


def manifest_path(paths: Paths) -> Path:
    return paths.state / "dbt_target" / "manifest.json"
