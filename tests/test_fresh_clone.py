"""Regression: a fresh clone has no state/ folder; services must create it instead of crashing."""

from cardplat.api.service import OpsService
from cardplat.core.paths import Paths


def test_ops_service_creates_missing_state_dir(tmp_path):
    paths = Paths(home=tmp_path)
    assert not paths.state.exists()
    OpsService(paths)
    assert (paths.state / "ops.db").exists()
