"""Plataforma como producto (E10-S3): un manifiesto declarativo `domains/<dominio>.yaml` provisiona el dominio:
carpetas del lake, esqueleto dbt con tests mínimos, entrada de catálogo con owner y su tarea en el DAG de
Airflow de la plataforma (E10-S2), que se genera desde todos los manifiestos."""

from __future__ import annotations

import json
from pathlib import Path

import yaml
from pydantic import BaseModel, ConfigDict, Field

from cardplat.core.paths import REPO, Paths

DOMAINS_DIR = REPO / "domains"
DBT_MODELS = REPO / "dbt" / "models"
DAGS_DIR = REPO / "infra" / "airflow" / "dags"
GEN_HEADER = "# GENERADO desde domains/{name}.yaml por cardplat.platform.domains — no editar a mano.\n"


class DomainModel(BaseModel):
    model_config = ConfigDict(extra="forbid")
    name: str = Field(pattern=r"^[a-z][a-z0-9_]+$")
    description: str
    sql: str
    tests: dict[str, list[str]] = {}


class DomainManifest(BaseModel):
    model_config = ConfigDict(extra="forbid")
    name: str = Field(pattern=r"^[a-z][a-z0-9_]+$")
    display_name: str
    owner: str
    description: str
    schedule: str = "0 6 * * *"
    sla_minutes: int = 60
    glossary: list[str] = []
    models: list[DomainModel]


def load_manifests(root: Path = DOMAINS_DIR) -> list[DomainManifest]:
    return [DomainManifest.model_validate(yaml.safe_load(p.read_text())) for p in sorted(root.glob("*.yaml"))]


def provision(m: DomainManifest, paths: Paths, dbt_models: Path = DBT_MODELS, dags: Path = DAGS_DIR) -> dict:
    created = []
    lake_dir = paths.lake / m.name
    lake_dir.mkdir(parents=True, exist_ok=True)
    created.append(str(lake_dir))
    mdir = dbt_models / m.name
    mdir.mkdir(parents=True, exist_ok=True)
    schema = {"version": 2, "models": []}
    for model in m.models:
        p = mdir / f"{model.name}.sql"
        p.write_text(
            f"-- {GEN_HEADER.format(name=m.name).strip('# ').strip()}\n-- {model.description}\n"
            + model.sql.strip()
            + "\n"
        )
        created.append(str(p))
        cols = [{"name": c, "data_tests": t} for c, t in model.tests.items()]
        schema["models"].append(
            {
                "name": model.name,
                "description": model.description,
                "config": {
                    "materialized": "external",
                    "meta": {
                        "owner": m.owner,
                        "domain": m.display_name,
                        "glossary": m.glossary,
                        "provisioned_by": f"domains/{m.name}.yaml",
                    },
                    "tags": [m.name],
                },
                "columns": cols,
            }
        )
    sp = mdir / "schema.yml"
    sp.write_text(
        GEN_HEADER.format(name=m.name) + yaml.safe_dump(schema, sort_keys=False, allow_unicode=True)
    )
    created.append(str(sp))
    dags.mkdir(parents=True, exist_ok=True)
    others = [x for x in load_manifests() if x.name != m.name]
    dag = dags / f"{PLATFORM_DAG}.py"
    dag.write_text(render_dag(sorted([*others, m], key=lambda x: x.name)))
    created.append(str(dag))
    entry = {
        "name": m.display_name,
        "owner": m.owner,
        "description": m.description,
        "manifest": f"domains/{m.name}.yaml",
        "models": [x.name for x in m.models],
    }
    cat_dir = paths.state / "catalog" / "domains"
    cat_dir.mkdir(parents=True, exist_ok=True)
    (cat_dir / f"{m.name}.json").write_text(json.dumps(entry, indent=2, ensure_ascii=False))
    created.append(str(cat_dir / f"{m.name}.json"))
    return {"domain": m.name, "created": created}


PLATFORM_DAG = "cardplat_daily"
# (step, owner agent) of the shared pipeline; each domain adds a dbt_<domain> step after the quality review.
CORE_HEAD = [("ingest", "Forja"), ("dbt_silver", "Forja"), ("quality", "Lupa")]
CORE_TAIL = [("recon", "Balanza"), ("dbt_gold", "Forja"), ("catalog", "Mapa"), ("summary", "Brújula")]
GROUPS = {
    "dbt_silver": "dbt",
    "quality": "dbt",
    "recon": "recon",
    "dbt_gold": "recon",
    "catalog": "catalog",
    "summary": "catalog",
}


def render_dag(manifests: list[DomainManifest]) -> str:
    """One platform DAG generated from every domain manifest (Airflow 3).

    ingest → dbt (silver, quality, one task per domain) → recon (+ gold) → catalog → verify, for one business day.
    The logical date is the business day; start and end come from the synthetic horizon. The tasks run in series
    (they share the DuckDB warehouse and the SQLite ledger)."""
    plan = (
        [[n, o, 60] for n, o in CORE_HEAD]
        + [[f"dbt_{m.name}", m.owner, m.sla_minutes] for m in manifests]
        + [[n, o, 60] for n, o in CORE_TAIL]
        + [["verify", "Juez", 60]]
    )
    names = ", ".join(f"domains/{m.name}.yaml" for m in manifests) or "(none)"
    header = (
        f"# GENERATED from {names} by cardplat.platform.domains — do not edit by hand.\n"
        "# Regenerate with `make domains`.\n"
    )
    return (
        header
        + f'''import json
import os
import subprocess
from datetime import datetime, timedelta, timezone

from airflow.providers.standard.operators.bash import BashOperator
from airflow.sdk import DAG, TaskGroup

APP = os.environ.get("CARDPLAT_REPO", os.path.expanduser("~/card-platform/app"))
DAG_ID = "{PLATFORM_DAG}"
# [step, owner agent, execution timeout in minutes]; dbt_<domain> steps come from the domain manifests
PLAN = {json.dumps(plan, ensure_ascii=False)}
GROUPS = {json.dumps(GROUPS)}
UV = "uv run --frozen --quiet python -m"


def horizon():
    """Business days of the synthetic horizon (start .. start + horizon - 1). Without data: no end date."""
    try:
        with open(os.path.join(APP, "lake/landing/reference/synth_config.json")) as f:
            cfg = json.load(f)
        start = datetime.fromisoformat(cfg["start"]).replace(tzinfo=timezone.utc)
        return start, start + timedelta(days=cfg["horizon"] - 1)
    except (OSError, ValueError, KeyError):
        return datetime(2026, 12, 1, tzinfo=timezone.utc), None


def to_ledger(state):
    def callback(context):
        ti = context["ti"]
        subprocess.run(
            UV.split() + ["cardplat.agents.airflow_ledger", "--state", state, "--dag-id", DAG_ID,
                          "--run-id", context["run_id"], "--task-id", ti.task_id, "--day", context["ds"],
                          "--try-number", str(ti.try_number), "--max-tries", str(ti.task.retries + 1)],
            cwd=APP, check=False, timeout=300,
        )
    return callback


def step(name, owner, minutes=60):
    return BashOperator(
        task_id=name,
        owner=owner,
        bash_command=(f"cd {{APP}} && {{UV}} cardplat.agents.step --step {{name}} --day {{{{{{{{ ds }}}}}}}} "
                      "--run-id airflow-{{{{ ds_nodash }}}} --attempt {{{{ ti.try_number }}}}"),
        execution_timeout=timedelta(minutes=minutes),
    )


START, END = horizon()
with DAG(
    dag_id=DAG_ID,
    description="Daily run of the card platform for one business day, generated from domains/*.yaml",
    schedule="@daily",
    start_date=START,
    end_date=END,
    catchup=True,
    max_active_runs=1,
    max_active_tasks=1,
    default_args={{
        "retries": 2,
        "retry_delay": timedelta(minutes=1),
        "on_success_callback": to_ledger("success"),
        "on_retry_callback": to_ledger("retry"),
        "on_failure_callback": to_ledger("failed"),
    }},
    tags=["cardplat"] + {json.dumps([m.name for m in manifests])},
) as dag:
    chain, groups = [], {{}}
    for name, owner, minutes in PLAN:
        group = GROUPS.get(name, "dbt" if name.startswith("dbt_") else None)
        if group is None:
            chain.append(step(name, owner, minutes))
            continue
        if group not in groups:
            groups[group] = TaskGroup(group_id=group)
        with groups[group]:
            chain.append(step(name, owner, minutes))
    for up, down in zip(chain, chain[1:]):
        up >> down
'''
    )


def provision_all(paths: Paths) -> list[dict]:
    return [provision(m, paths) for m in load_manifests()]


if __name__ == "__main__":
    from cardplat.core.paths import get_paths

    print(json.dumps(provision_all(get_paths().ensure()), indent=2, ensure_ascii=False))
