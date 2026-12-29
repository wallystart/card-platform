"""Backfill seguro de un día (E5-S5): borrar-y-reescribir la partición, reconstruir y comparar totales."""

from __future__ import annotations

import duckdb

from cardplat.core.manifest import RunManifest, new_run_id
from cardplat.core.paths import Paths


def day_totals(paths: Paths, day: str) -> dict:
    s = paths.silver
    q = lambda sql: duckdb.sql(sql).fetchall()[0]  # noqa: E731
    t = q(
        f"select count(*), coalesce(sum(billing_amount_minor),0) from read_parquet('{s}/transactions.parquet') "
        f"where auth_date = date '{day}'"
    )
    p = q(
        f"select count(*), coalesce(sum(billing_amount_minor),0) from read_parquet('{s}/presentments.parquet') "
        f"where presentment_date = date '{day}'"
    )
    st = q(
        f"select count(*), coalesce(sum(net_minor),0) from read_parquet('{s}/settlements.parquet') "
        f"where settlement_date = date '{day}'"
    )
    e = q(f"select count(*) from read_parquet('{paths.lake}/recon/recon_exceptions.parquet')")
    return {
        "transactions": list(t),
        "presentments": list(p),
        "settlements": list(st),
        "recon_exceptions": e[0],
    }


def replay(paths: Paths, day: str, seed: int = 0) -> RunManifest:
    from cardplat.ingest.bronze import Ingestor
    from cardplat.recon.engine import reconcile
    from cardplat.transform import build

    m = RunManifest(
        run_id=new_run_id("replay"), seed=seed, business_date=day, params={"mode": "replay", "day": day}
    )
    with m.stage("totals_before"):
        before = day_totals(paths, day)
    with m.stage("reingest"):
        m.row_counts.update(Ingestor(paths, m.run_id).day(day))
    with m.stage("dbt_silver"):
        if not build(paths, "silver")["success"]:
            raise RuntimeError("dbt silver falló en replay")
    with m.stage("reconcile"):
        m.row_counts.update(reconcile(paths, None, paths.runs / m.run_id))
    with m.stage("dbt_gold"):  # gold depende de silver y de la conciliación: también se reconstruye
        if not build(paths, "gold")["success"]:
            raise RuntimeError("dbt gold falló en replay")
    with m.stage("totals_after"):
        after = day_totals(paths, day)
    m.extra = {"before": before, "after": after, "totals_equal": before == after}
    m.result = "ok" if before == after else "failed"
    m.write(paths.runs)
    return m
