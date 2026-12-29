"""E10-S2: platform DAG generated from domains/*.yaml, agent steps and Airflow callbacks to the ledger."""

import importlib.util
import json
import sqlite3
import sys
import textwrap
import types

import pytest
import yaml

from cardplat.agents import airflow_ledger, step
from cardplat.core.paths import REPO, get_paths
from cardplat.platform.domains import DomainManifest, load_manifests, render_dag
from cardplat.synth.generator import generate
from cardplat.verifier import checks as K


# ---------------------------------------------------------------- minimal stub of the Airflow 3 API used by the DAG
class _Op:
    def __init__(self, task_id, owner, bash_command, execution_timeout, **_):
        self.task_id, self.owner, self.cmd, self.timeout = task_id, owner, bash_command, execution_timeout
        self.group = _Group.current
        self.downstream = []
        _DAG.current.tasks.append(self)

    def __rshift__(self, other):
        self.downstream.append(other)
        return other


class _Group:
    current = None

    def __init__(self, group_id):
        self.group_id = group_id

    def __enter__(self):
        _Group.current = self

    def __exit__(self, *a):
        _Group.current = None


class _DAG:
    current = None

    def __init__(self, **kw):
        self.kw, self.tasks = kw, []

    def __enter__(self):
        _DAG.current = self
        return self

    def __exit__(self, *a):
        pass


def _load_dag(source: str, tmp_path, monkeypatch):
    mods = {
        "airflow": types.ModuleType("airflow"),
        "airflow.sdk": types.ModuleType("airflow.sdk"),
        "airflow.providers": types.ModuleType("airflow.providers"),
        "airflow.providers.standard": types.ModuleType("airflow.providers.standard"),
        "airflow.providers.standard.operators": types.ModuleType("airflow.providers.standard.operators"),
        "airflow.providers.standard.operators.bash": types.ModuleType("bash"),
    }
    mods["airflow.sdk"].DAG, mods["airflow.sdk"].TaskGroup = _DAG, _Group
    mods["airflow.providers.standard.operators.bash"].BashOperator = _Op
    for k, v in mods.items():
        monkeypatch.setitem(sys.modules, k, v)
    p = tmp_path / "dag.py"
    p.write_text(source)
    spec = importlib.util.spec_from_file_location("generated_dag", p)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod.dag


def _chain(dag):
    first = [t for t in dag.tasks if not any(t in u.downstream for u in dag.tasks)]
    assert len(first) == 1
    out, t = [], first[0]
    while t:
        out.append(t)
        assert len(t.downstream) <= 1
        t = t.downstream[0] if t.downstream else None
    return out


def test_e10_s2_ac1_dag_desde_manifiestos(tmp_path, monkeypatch):
    dag = _load_dag(render_dag(load_manifests()), tmp_path, monkeypatch)
    chain = _chain(dag)
    names = [t.task_id for t in chain]
    assert len(chain) == len(dag.tasks)
    assert names[0] == "ingest" and names[-1] == "verify"
    groups = [t.group.group_id if t.group else t.task_id for t in chain]
    order = [g for i, g in enumerate(groups) if i == 0 or g != groups[i - 1]]
    assert order == ["ingest", "dbt", "recon", "catalog", "verify"]
    fraude = next(t for t in chain if t.task_id == "dbt_fraude")
    assert fraude.owner == "Lupa" and fraude.group.group_id == "dbt"
    assert all("cardplat.agents.step --step " + t.task_id in t.cmd and "{{ ds }}" in t.cmd for t in chain)
    da = dag.kw["default_args"]
    assert da["retries"] >= 1
    assert all(callable(da[k]) for k in ("on_success_callback", "on_retry_callback", "on_failure_callback"))
    assert dag.kw["catchup"] and dag.kw["max_active_runs"] == 1 and dag.kw["max_active_tasks"] == 1

    # a new manifest adds its task, no code change
    extra = yaml.safe_load((REPO / "domains/fraude.yaml").read_text()) | {
        "name": "riesgo",
        "owner": "Brújula",
    }
    ms = [*load_manifests(), DomainManifest.model_validate(extra)]
    dag2 = _load_dag(render_dag(ms), tmp_path, monkeypatch)
    t = {x.task_id: x for x in dag2.tasks}["dbt_riesgo"]
    assert t.owner == "Brújula" and len(dag2.tasks) == len(dag.tasks) + 1


def _plan_steps():
    src = render_dag(load_manifests())
    line = next(x for x in src.splitlines() if x.startswith("PLAN = "))
    return [s for s, _, _ in json.loads(line.removeprefix("PLAN = "))]


@pytest.fixture(scope="module")
def two_homes(tmp_path_factory):
    homes = []
    for name in ("by_day", "by_step"):
        h = get_paths(tmp_path_factory.mktemp(name)).ensure()
        generate(h.lake, seed=9, users=300, days=3)
        homes.append(h)
    return homes


def test_e10_s2_ac2_pasos_igual_que_make_day(two_homes):
    from cardplat.agents.day import run_days

    by_day, by_step = two_homes
    day = "2026-12-01"
    assert run_days(by_day, [day], full_last=False)[0]["verdict"] == "PASS"
    for s in _plan_steps():
        r = step.run_step(by_step, s, day, "airflow-test")
        assert r["ok"], (s, r)
    assert K.layer_hashes(by_step) == K.layer_hashes(by_day)

    db = sqlite3.connect(by_step.state / "agents.db")
    rows = db.execute("select agent, kind, status from tasks where story='E10-S2'").fetchall()
    kinds = {k: a for a, k, _ in rows}
    assert kinds["ingest"] == "Forja" and kinds["reconcile"] == "Balanza" and kinds["verify"] == "Juez"
    assert kinds["resolve"] == "Aduana" and kinds["dbt_domain"] == "Forja" and kinds["catalog"] == "Mapa"
    assert all(s in ("done", "pendiente_humano") for _, _, s in rows)


def test_e10_s2_ac3_falla_y_callbacks(two_homes, tmp_path):
    import random

    from cardplat.synth.pan import make_pan

    _, h = two_homes
    leak = h.silver / "leak.csv"
    leak.write_text(f"x,{make_pan(random.Random(1))}\n")
    try:
        rc = step.main(["--home", str(h.home), "--day", "2026-12-01", "--step", "verify", "--run-id", "t"])
    finally:
        leak.unlink()
    assert rc == 1

    args = ["--home", str(h.home), "--dag-id", "cardplat_daily", "--run-id", "r1", "--task-id", "recon.recon"]
    airflow_ledger.main(
        [*args, "--state", "retry", "--day", "2026-12-02", "--try-number", "1", "--max-tries", "3"]
    )
    airflow_ledger.main(
        [*args, "--state", "failed", "--day", "2026-12-02", "--try-number", "3", "--max-tries", "3"]
    )
    db = sqlite3.connect(h.state / "agents.db")
    msgs = [m for (m,) in db.execute("select msg from events where agent='Airflow'")]
    assert "airflow.retry" in msgs and "airflow.failed" in msgs
    props = db.execute("select ref, status from proposals where agent='Airflow'").fetchall()
    assert props == [("airflow-2026-12-02-recon.recon", "pendiente_humano")]


def test_e10_s2_dag_en_repo_al_dia():
    """The committed DAG is the one the manifests generate (run `make domains` after editing domains/*.yaml)."""
    committed = (REPO / "infra/airflow/dags/cardplat_daily.py").read_text()
    assert committed == render_dag(load_manifests()), textwrap.shorten("run make domains", 40)
