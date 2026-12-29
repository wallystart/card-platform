"""Orquestación determinista de etapas (sin agentes). Los agentes (E8) llaman a estas mismas herramientas."""

from __future__ import annotations

STAGES: list = []  # funciones (m, paths, args) -> dict[tabla, filas]


def stage(fn):
    STAGES.append(fn)
    return fn


def run_all(m, paths, args) -> None:
    for fn in STAGES:
        with m.stage(fn.__name__):
            counts = fn(m, paths, args) or {}
            m.row_counts.update(counts)


@stage
def resolve_playbooks(m, paths, args):
    from cardplat.playbooks.cli import run

    out = run(args.days)
    m.extra["programs"] = {c: {k: v["status"] for k, v in d["programs"].items()} for c, d in out.items()}
    return {"program_configs": sum(len(d["programs"]) for d in out.values())}


@stage
def generate(m, paths, args):
    import shutil

    from cardplat.core.paths import get_paths
    from cardplat.synth.generator import generate as gen

    # las acciones de operadores (consola/API) son entradas externas: sobreviven a la regeneración
    ops_src = get_paths(args.ops_inputs) if getattr(args, "ops_inputs", None) else paths
    ops_files = {
        f.relative_to(ops_src.lake): f.read_bytes()
        for f in (ops_src.landing / "internal" / "events").glob("date=*/region=*/console.jsonl")
    }
    for sub in ("landing", "_truth"):  # regenerar desde cero es parte de la reproducibilidad
        shutil.rmtree(paths.lake / sub, ignore_errors=True)
    counts = gen(
        paths.lake,
        seed=args.seed,
        start=args.start,
        days=args.days,
        users=args.users,
        scenario=getattr(args, "scenario", "base"),
    )
    for rel, data in ops_files.items():
        (paths.lake / rel).parent.mkdir(parents=True, exist_ok=True)
        (paths.lake / rel).write_bytes(data)
    m.extra["ops_inputs_preserved"] = len(ops_files)
    m.extra["truth_anomalies"] = counts.pop("truth_anomalies")
    return {f"synth.{k}": v for k, v in counts.items()}


@stage
def ingest(m, paths, args):
    from cardplat.ingest.bronze import Ingestor, landing_days

    ing = Ingestor(paths, m.run_id)
    totals = ing.snapshots()
    for day in landing_days(paths):
        for k, v in ing.day(day).items():
            totals[k] = totals.get(k, 0) + v
    return totals


@stage
def dbt_silver(m, paths, args):
    from cardplat.transform import build

    r = build(paths, "silver")
    m.extra["dbt_silver"] = {
        "success": r["success"],
        "failed": [x["name"] for x in r["results"] if x["status"] not in ("success", "pass")],
    }
    if not r["success"]:
        raise RuntimeError(f"dbt silver falló: {m.extra['dbt_silver']['failed']}")
    return {"dbt.silver_nodes": len(r["results"])}


@stage
def reconcile(m, paths, args):
    from cardplat.ingest.bronze import landing_days
    from cardplat.recon.engine import reconcile as rec

    # corte = último día del horizonte: igual que la corrida diaria incremental (V4 compara ambas)
    return rec(paths, landing_days(paths)[-1], paths.runs / m.run_id)


@stage
def dbt_gold(m, paths, args):
    from cardplat.transform import build

    r = build(paths, "gold")
    failed = [x["name"] for x in r["results"] if x["status"] not in ("success", "pass")]
    m.extra["dbt_gold"] = {"success": r["success"], "failed": failed}
    if not r["success"]:
        raise RuntimeError(f"dbt gold falló: {failed}")
    return {"dbt.gold_nodes": len(r["results"])}
