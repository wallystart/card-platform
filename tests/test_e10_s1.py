import json
import subprocess

import pytest

from cardplat.core.paths import REPO
from cardplat.ops.next_day import next_day


def test_e10_s1_ac1_proximo_dia(tmp_home):
    ref = tmp_home.landing / "reference"
    ref.mkdir(parents=True)
    (ref / "synth_config.json").write_text(json.dumps({"start": "2026-12-01", "horizon": 3}))
    assert next_day(tmp_home.home) == "2026-12-01"
    wm = tmp_home.state / "ingest_watermark.json"
    wm.write_text(json.dumps({"last_day": "2026-12-01"}))
    assert next_day(tmp_home.home) == "2026-12-02"
    wm.write_text(json.dumps({"last_day": "2026-12-03"}))
    assert next_day(tmp_home.home) == "DONE"
    s = (REPO / "scripts/gilbert_day.sh").read_text()
    assert "cardplat.ops.next_day" in s and "cardplat.agents.day" in s and "flock" in s


GILBERT_PROBE = (
    "crontab -l 2>/dev/null; echo ===; "
    "docker inspect -f '{{.State.Health.Status}}' card-platform-airflow-airflow-scheduler-1 2>/dev/null; echo ===; "
    "cd ~/card-platform/airflow 2>/dev/null && docker compose exec -T airflow-scheduler airflow dags list -o json "
    "2>/dev/null; echo ===; cat ~/card-platform/app/state/ingest_watermark.json"
)


def scheduling_active(probe: str) -> dict:
    """Active = an uncommented cron line that runs gilbert_day.sh, or the Airflow DAG unpaused with a healthy scheduler."""
    cron, health, dags, watermark = (probe.split("===") + ["", "", "", ""])[:4]
    cron_on = any(
        "card-platform/app/scripts/gilbert_day.sh" in line and not line.lstrip().startswith("#")
        for line in cron.splitlines()
    )
    try:
        dag = next(d for d in json.loads(dags.strip() or "[]") if d.get("dag_id") == "cardplat_daily")
        unpaused = str(dag.get("is_paused")).lower() == "false"
    except (StopIteration, ValueError):
        unpaused = False
    airflow_on = unpaused and health.strip() == "healthy"
    return {"cron": cron_on, "airflow": airflow_on, "processed": '"last_day"' in watermark}


def test_e10_s1_ac2_programacion_activa_en_gilbert():
    # the rule, with fixed inputs: a commented cron line does not count
    assert not scheduling_active(
        "#*/10 * * * * ~/card-platform/app/scripts/gilbert_day.sh # card-platform\n==="
    )["cron"]
    assert scheduling_active("*/10 * * * * ~/card-platform/app/scripts/gilbert_day.sh # card-platform\n===")[
        "cron"
    ]
    paused = '[{"dag_id": "cardplat_daily", "is_paused": "True"}]'
    assert not scheduling_active(f"===healthy==={paused}===")["airflow"]
    assert scheduling_active('===healthy===[{"dag_id": "cardplat_daily", "is_paused": "False"}]===')[
        "airflow"
    ]
    try:
        r = subprocess.run(
            ["ssh", "-o", "BatchMode=yes", "-o", "ConnectTimeout=4", "gilbert", GILBERT_PROBE],
            capture_output=True,
            text=True,
            timeout=60,
        )
    except Exception:
        pytest.skip("ssh no disponible")
    if r.returncode == 255:
        pytest.skip("gilbert fuera de la red")
    state = scheduling_active(r.stdout)
    assert state["cron"] or state["airflow"], state
    assert state["processed"], state
