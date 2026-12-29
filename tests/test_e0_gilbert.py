import socket
import subprocess

import pytest

from cardplat.core.paths import REPO


def test_e0_s3_ac1_ssh_por_clave():
    if socket.gethostname().startswith("gilbert"):
        pytest.skip("corre en Gilbert: el acceso por clave se prueba desde la máquina de desarrollo")
    try:
        r = subprocess.run(
            ["ssh", "-o", "BatchMode=yes", "-o", "ConnectTimeout=4", "gilbert", "true"],
            capture_output=True,
            timeout=10,
        )
    except Exception:
        pytest.skip("ssh no disponible")
    if r.returncode == 255 and b"Could not resolve" in r.stderr:
        pytest.skip("gilbert fuera de la red")
    assert r.returncode == 0, r.stderr


def test_e0_s3_ac2_gilbert_md():
    t = (REPO / "docs/GILBERT.md").read_text()
    for k in ["CPU", "RAM", "Disco", "Puertos", "Decisión"]:
        assert k in t
