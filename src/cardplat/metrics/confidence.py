"""Computed confidence of each metric (E4-S4): % of rows that passed the quality tests in its source tables ×
% of reconciled transactions in the period. Not made up: it comes from the dbt run_results and the reconciliation."""

from __future__ import annotations

import json

import duckdb
import yaml

from cardplat.core.paths import REPO, Paths

DICT = REPO / "metrics" / "dictionary.yaml"


def load_dictionary() -> list[dict]:
    return yaml.safe_load(DICT.read_text())["metrics"]


def _test_failures(paths: Paths) -> dict[str, list[int]]:
    """model → list of failed rows per test (from the run_results saved per layer)."""
    man_p = paths.state / "dbt_target" / "manifest.json"
    if not man_p.exists():
        return {}
    nodes = json.loads(man_p.read_text())["nodes"]
    out: dict[str, list[int]] = {}
    for f in sorted(paths.state.glob("dbt_run_results_*.json")):
        for r in json.loads(f.read_text())["results"]:
            n = nodes.get(r["unique_id"])
            if not n or n["resource_type"] != "test":
                continue
            for dep in n["depends_on"]["nodes"]:
                if dep.startswith("model."):
                    out.setdefault(dep.split(".")[-1], []).append(int(r.get("failures") or 0))
    return out


def quality_pass_rate(paths: Paths, tables: list[str]) -> float:
    fails = _test_failures(paths)
    ok = total = 0
    for t in tables:
        p = paths.silver / f"{t}.parquet"
        if not p.exists() or t not in fails:
            continue
        rows = duckdb.sql(f"select count(*) from read_parquet('{p}')").fetchall()[0][0]
        for f in fails[t]:
            total += rows
            ok += max(0, rows - f)
    return ok / total if total else 1.0


def reconciled_rate(paths: Paths) -> float:
    p = paths.lake / "recon" / "recon_transactions.parquet"
    if not p.exists():
        return 0.0
    s, n = duckdb.sql(
        f"select count(*) filter (where state='SETTLED'), count(*) filter (where presentment_id is not "
        f"null) from read_parquet('{p}')"
    ).fetchall()[0]
    return s / n if n else 0.0


def confidence(paths: Paths, tables: list[str] | None = None) -> dict:
    tables = tables or ["transactions", "presentments", "settlements", "usdc_transfers", "cards", "users"]
    q, r = quality_pass_rate(paths, tables), reconciled_rate(paths)
    return {
        "quality_pass_rate": round(q, 4),
        "reconciled_rate": round(r, 4),
        "confidence": round(q * r, 4),
        "tables": tables,
    }


def metric_values(paths: Paths) -> list[dict]:
    out = []
    rr = reconciled_rate(paths)
    for m in load_dictionary():
        sql = m["sql"].format(gold=paths.gold, silver=paths.silver, recon=paths.lake / "recon")
        try:
            v = duckdb.sql(sql).fetchall()[0][0]
            err = None
        except Exception as e:  # noqa: BLE001
            v, err = None, repr(e)
        q = quality_pass_rate(paths, m["sources"])
        out.append(
            {
                "name": m["name"],
                "label": m["label"],
                "value": v,
                "unit": m["unit"],
                "owner": m["owner"],
                "definition": m["definition"],
                "sql": m["sql"],
                "sources": m["sources"],
                "quality_pass_rate": round(q, 4),
                "reconciled_rate": round(rr, 4),
                "confidence": round(q * rr, 4),
                "error": err,
            }
        )
    return out
