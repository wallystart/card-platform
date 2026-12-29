import pytest

from cardplat import cli
from cardplat.core.paths import get_paths

SMALL = dict(seed=5, users=400, days=5)


@pytest.fixture
def tmp_home(tmp_path):
    return get_paths(tmp_path).ensure()


@pytest.fixture(scope="session")
def pipeline_home(tmp_path_factory):
    """Pipeline completo (chico) corrido una vez por sesión de tests."""
    home = tmp_path_factory.mktemp("pipe")
    rc = cli.main(
        [
            "--home",
            str(home),
            "run",
            "--seed",
            str(SMALL["seed"]),
            "--users",
            str(SMALL["users"]),
            "--days",
            str(SMALL["days"]),
            "--run-id",
            "test-run",
        ]
    )
    assert rc == 0
    return get_paths(home)


@pytest.fixture(scope="session")
def agent_home(tmp_path_factory):
    """Horizonte agéntico completo a escala chica (Atlas + equipo + Juez cada día)."""
    from cardplat.agents.day import run_days
    from cardplat.ingest.bronze import landing_days
    from cardplat.synth.generator import generate

    home = get_paths(tmp_path_factory.mktemp("agents")).ensure()
    generate(home.lake, seed=9, users=300, days=7)
    days = landing_days(home)
    results = run_days(home, days, full_last=False)
    return home, days, results
