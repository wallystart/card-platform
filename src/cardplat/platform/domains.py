"""Plataforma como producto (E10-S3): un manifiesto declarativo `domains/<dominio>.yaml` provisiona el dominio:
carpetas del lake, esqueleto dbt con tests mínimos, entrada de catálogo con owner y DAG de Airflow generado."""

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
    dag = dags / f"dominio_{m.name}.py"
    dag.write_text(render_dag(m))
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


def render_dag(m: DomainManifest) -> str:
    """DAG generado desde configuración: ingest → dbt (modelos del dominio) → recon → catálogo → verify."""
    return (
        GEN_HEADER.format(name=m.name)
        + f'''import os
from datetime import datetime, timedelta

from airflow import DAG
from airflow.operators.bash import BashOperator

REPO = os.environ.get("CARDPLAT_REPO", os.path.expanduser("~/card-platform/app"))
DEFAULT_ARGS = {{"owner": "{m.owner}", "retries": 2, "retry_delay": timedelta(minutes=5),
                "sla": timedelta(minutes={m.sla_minutes})}}


def _ledger(status):
    def cb(context):
        import subprocess

        subprocess.run(["uv", "run", "python", "scripts/ledger.py", "log", "--agent", "airflow", "--story",
                        "dominio-{m.name}", "--kind", context["task_instance"].task_id, "--status", status],
                       cwd=REPO, check=False)
    return cb


with DAG(dag_id="dominio_{m.name}", description="{m.description}", schedule="{m.schedule}",
         start_date=datetime(2026, 12, 1), catchup=False, default_args=DEFAULT_ARGS, tags=["{m.name}", "cardplat"],
         on_success_callback=_ledger("done"), on_failure_callback=_ledger("failed")) as dag:
    ingest = BashOperator(task_id="ingest", bash_command=f"cd {{REPO}} && make day DAY={{{{{{{{ ds }}}}}}}}")
    dbt = BashOperator(task_id="dbt_{m.name}",
                       bash_command=f"cd {{REPO}} && uv run dbt build --select {m.name} --project-dir dbt "
                                    "--profiles-dir dbt")
    recon = BashOperator(task_id="recon", bash_command=f"cd {{REPO}} && uv run python -m cardplat.cli replay "
                                                       "--day {{{{ ds }}}}")
    catalog = BashOperator(task_id="catalog", bash_command=f"cd {{REPO}} && make catalog")
    verify = BashOperator(task_id="verify", bash_command=f"cd {{REPO}} && make verify")
    ingest >> dbt >> recon >> catalog >> verify
'''
    )


def provision_all(paths: Paths) -> list[dict]:
    return [provision(m, paths) for m in load_manifests()]


if __name__ == "__main__":
    from cardplat.core.paths import get_paths

    print(json.dumps(provision_all(get_paths().ensure()), indent=2, ensure_ascii=False))
