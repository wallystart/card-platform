import json
import logging
import re

from cardplat import cli
from cardplat.core.log import JsonFormatter
from cardplat.core.paths import REPO

SMALL = ["--days", "2", "--users", "60"]


def test_e0_s1_ac1_paquete_importa():
    import cardplat  # noqa: F401


def test_e0_s1_ac2_makefile_tiene_objetivos():
    mk = (REPO / "Makefile").read_text()
    for t in ["setup", "test", "lint", "run", "verify", "demo", "clean"]:
        assert re.search(rf"^{t}:", mk, re.M), t


def _run(home, run_id):
    rc = cli.main(["--home", str(home), "run", "--seed", "7", *SMALL, "--run-id", run_id])
    assert rc == 0
    return json.loads((home / "runs" / run_id / "manifest.json").read_text())


def test_e0_s2_ac1_misma_semilla_mismos_conteos(tmp_path):
    a = _run(tmp_path / "a", "r1")
    b = _run(tmp_path / "b", "r2")
    assert a["row_counts"] == b["row_counts"]


def test_e0_s2_ac2_manifiesto_completo(tmp_path):
    m = _run(tmp_path, "r1")
    for k in ["run_id", "seed", "business_date", "git_sha", "params", "stages", "row_counts", "result"]:
        assert k in m
    assert m["result"] == "ok"
    assert all("seconds" in s for s in m["stages"].values())


def test_e0_s2_ac3_logs_json():
    rec = logging.LogRecord("x", logging.INFO, "f", 1, "hola", None, None)
    rec.fields = {"run_id": "r"}
    d = json.loads(JsonFormatter().format(rec))
    assert d["msg"] == "hola" and d["run_id"] == "r"
