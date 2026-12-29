# GENERATED from domains/fraude.yaml by cardplat.platform.domains — do not edit by hand.
# Regenerate with `make domains`.
import json
import os
import subprocess
from datetime import datetime, timedelta, timezone

from airflow.providers.standard.operators.bash import BashOperator
from airflow.sdk import DAG, TaskGroup

APP = os.environ.get("CARDPLAT_REPO", os.path.expanduser("~/card-platform/app"))
DAG_ID = "cardplat_daily"
# [step, owner agent, execution timeout in minutes]; dbt_<domain> steps come from the domain manifests
PLAN = [["ingest", "Forja", 60], ["dbt_silver", "Forja", 60], ["quality", "Lupa", 60], ["dbt_fraude", "Lupa", 60], ["recon", "Balanza", 60], ["dbt_gold", "Forja", 60], ["catalog", "Mapa", 60], ["summary", "Brújula", 60], ["verify", "Juez", 60]]
GROUPS = {"dbt_silver": "dbt", "quality": "dbt", "recon": "recon", "dbt_gold": "recon", "catalog": "catalog", "summary": "catalog"}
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
        bash_command=(f"cd {APP} && {UV} cardplat.agents.step --step {name} --day {{{{ ds }}}} "
                      "--run-id airflow-{{ ds_nodash }} --attempt {{ ti.try_number }}"),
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
    default_args={
        "retries": 2,
        "retry_delay": timedelta(minutes=1),
        "on_success_callback": to_ledger("success"),
        "on_retry_callback": to_ledger("retry"),
        "on_failure_callback": to_ledger("failed"),
    },
    tags=["cardplat"] + ["fraude"],
) as dag:
    chain, groups = [], {}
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
