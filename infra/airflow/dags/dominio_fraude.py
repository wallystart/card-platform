# GENERADO desde domains/fraude.yaml por cardplat.platform.domains — no editar a mano.
import os
from datetime import datetime, timedelta

from airflow import DAG
from airflow.operators.bash import BashOperator

REPO = os.environ.get("CARDPLAT_REPO", os.path.expanduser("~/card-platform/app"))
DEFAULT_ARGS = {"owner": "Lupa", "retries": 2, "retry_delay": timedelta(minutes=5),
                "sla": timedelta(minutes=60)}


def _ledger(status):
    def cb(context):
        import subprocess

        subprocess.run(["uv", "run", "python", "scripts/ledger.py", "log", "--agent", "airflow", "--story",
                        "dominio-fraude", "--kind", context["task_instance"].task_id, "--status", status],
                       cwd=REPO, check=False)
    return cb


with DAG(dag_id="dominio_fraude", description="Señales de fraude a partir de bloqueos de consola y rechazos por sospecha (datos sintéticos).", schedule="30 6 * * *",
         start_date=datetime(2026, 12, 1), catchup=False, default_args=DEFAULT_ARGS, tags=["fraude", "cardplat"],
         on_success_callback=_ledger("done"), on_failure_callback=_ledger("failed")) as dag:
    ingest = BashOperator(task_id="ingest", bash_command=f"cd {REPO} && make day DAY={{{{ ds }}}}")
    dbt = BashOperator(task_id="dbt_fraude",
                       bash_command=f"cd {REPO} && uv run dbt build --select fraude --project-dir dbt "
                                    "--profiles-dir dbt")
    recon = BashOperator(task_id="recon", bash_command=f"cd {REPO} && uv run python -m cardplat.cli replay "
                                                       "--day {{ ds }}")
    catalog = BashOperator(task_id="catalog", bash_command=f"cd {REPO} && make catalog")
    verify = BashOperator(task_id="verify", bash_command=f"cd {REPO} && make verify")
    ingest >> dbt >> recon >> catalog >> verify
