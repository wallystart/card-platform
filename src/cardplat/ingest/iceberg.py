"""E3-S4 (opcional): bronze/silver también como tablas Apache Iceberg (pyiceberg + catálogo SQL sobre SQLite).
Un snapshot por día de negocio → time travel: "¿qué sabía el lake al cierre del día X?"."""

from __future__ import annotations

import pyarrow as pa
import pyarrow.compute as pc
import pyarrow.parquet as pq

from cardplat.core.paths import Paths

NS = "cardplat"


def catalog(paths: Paths):
    from pyiceberg.catalog.sql import SqlCatalog

    (paths.state / "iceberg").mkdir(parents=True, exist_ok=True)
    (paths.lake / "iceberg").mkdir(parents=True, exist_ok=True)
    cat = SqlCatalog(
        NS,
        uri=f"sqlite:///{paths.state / 'iceberg' / 'catalog.db'}",
        warehouse=f"file://{paths.lake / 'iceberg'}",
    )
    if (NS,) not in cat.list_namespaces():
        cat.create_namespace(NS)
    return cat


def _strip_meta(tbl: pa.Table) -> pa.Table:
    return tbl.drop_columns([c for c in tbl.column_names if c in ("_ingested_at", "_run_id")])


def publish_bronze_presentments(paths: Paths, days: list[str]) -> list[dict]:
    """Agrega cada día de bronze.presentments como un snapshot (append) de la tabla Iceberg."""
    cat = catalog(paths)
    ident = f"{NS}.bronze_presentments"
    if cat.table_exists(ident):
        cat.drop_table(ident)
    out, table = [], None
    for d in days:
        f = paths.bronze / "presentments" / f"date={d}" / "data.parquet"
        if not f.exists():
            continue
        t = _strip_meta(pq.read_table(f))
        if t.num_rows == 0:
            continue
        t = t.append_column("business_date", pa.array([d] * t.num_rows, pa.string()))
        if table is None:
            table = cat.create_table(ident, schema=t.schema)
        table.append(t)
        snap = table.current_snapshot()
        out.append(
            {"day": d, "snapshot_id": snap.snapshot_id, "rows_total": table.scan().to_arrow().num_rows}
        )
    return out


def time_travel(paths: Paths, snapshot_id: int) -> dict:
    t = catalog(paths).load_table(f"{NS}.bronze_presentments")
    then = t.scan(snapshot_id=snapshot_id).to_arrow()
    now = t.scan().to_arrow()
    return {
        "rows_then": then.num_rows,
        "rows_now": now.num_rows,
        "max_day_then": pc.max(then["business_date"]).as_py(),
        "max_day_now": pc.max(now["business_date"]).as_py(),
        "snapshots": len(t.metadata.snapshots),
    }
