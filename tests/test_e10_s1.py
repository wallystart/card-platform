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


def test_e10_s1_ac2_cron_en_gilbert():
    try:
        r = subprocess.run(
            [
                "ssh",
                "-o",
                "BatchMode=yes",
                "-o",
                "ConnectTimeout=4",
                "gilbert",
                "crontab -l; cat ~/card-platform/app/state/ingest_watermark.json",
            ],
            capture_output=True,
            text=True,
            timeout=15,
        )
    except Exception:
        pytest.skip("ssh no disponible")
    if r.returncode == 255:
        pytest.skip("gilbert fuera de la red")
    assert "card-platform/app/scripts/gilbert_day.sh" in r.stdout
    assert '"last_day"' in r.stdout
