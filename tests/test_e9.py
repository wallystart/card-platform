import json
import shutil
import sqlite3

import duckdb
import pyarrow.parquet as pq
import pytest
import yaml

from cardplat.core.paths import REPO, get_paths
from cardplat.verifier import checks as K
from cardplat.verifier import cli as juez


@pytest.fixture
def home_copy(pipeline_home, tmp_path):
    dst = tmp_path / "h"
    shutil.copytree(
        pipeline_home.home, dst, ignore=shutil.ignore_patterns("*.duckdb", "dbt_target", "dbt_logs")
    )
    return get_paths(dst)


def _filter_parquet(path, where):
    tbl = duckdb.sql(f"select * from read_parquet('{path}') where {where}").to_arrow_table()
    pq.write_table(tbl, path)


def test_e9_s1_ac1_ac_sin_test(tmp_path):
    (tmp_path / "specs").mkdir()
    (tmp_path / "tests").mkdir()
    (tmp_path / "specs/E99-S1-x.md").write_text("# E99-S1 x\n## Criterios\n- **AC-1** a\n- **AC-2** b\n")
    (tmp_path / "tests/test_x.py").write_text("def test_e99_s1_ac1_algo():\n    pass\n")
    c = K.v1_spec_tests(run_pytest=False, specs_dir=tmp_path / "specs", tests_dir=tmp_path / "tests")
    assert c.status == "FAIL" and c.evidence["sin_test"] == ["E99-S1/AC-2"]


def test_e9_s1_ac2_repo_trazable():
    c = K.v1_spec_tests(run_pytest=False)
    assert c.status == "PASS", c.evidence["sin_test"]


def test_e9_s2_ac1_dinero_cierra(pipeline_home):
    assert K.v2_money(pipeline_home).status == "PASS"


def test_e9_s2_ac2_diferencia_sin_explicar(home_copy):
    _filter_parquet(home_copy.lake / "recon/recon_exceptions.parquet", "type <> 'SETTLEMENT_SHORT'")
    c = K.v2_money(home_copy)
    assert c.status == "FAIL" and any(p["ecuacion"] == "C" for p in c.evidence["problemas"])


def test_e9_s3_ac1_pan_y_email_plantados(home_copy):
    import random

    from cardplat.synth.pan import make_pan

    (home_copy.silver / "leak.csv").write_text(f"x,{make_pan(random.Random(3))}\n")
    (home_copy.runs / "nota.md").write_text("contacto: alguien@ejemplo.com\n")
    c = K.v3_security(home_copy)
    where = [h["donde"] for h in c.evidence["hallazgos"]]
    assert c.status == "FAIL" and any("leak.csv" in w for w in where) and any("nota.md" in w for w in where)


def test_e9_s3_ac2_sin_falsos_positivos(pipeline_home):
    from cardplat.synth.pan import find_pans

    assert not find_pans(
        "id 12345678-1234-1234-1234-123456789012 t=0.07393193244934082 0xabc1234567890123456"
    )
    assert K.v3_security(pipeline_home).status == "PASS"


def test_e9_s4_ac1_reejecucion_identica(pipeline_home):
    c = K.v4_idempotency(pipeline_home)
    assert c.status == "PASS", c.evidence


def test_e9_s4_ac2_hash_independiente_del_orden(tmp_path):
    import pyarrow as pa

    a, b = tmp_path / "a.parquet", tmp_path / "b.parquet"
    pq.write_table(pa.table({"x": [1, 2, 3], "y": ["a", "b", "c"]}), a)
    pq.write_table(pa.table({"x": [3, 1, 2], "y": ["c", "a", "b"]}), b)
    assert K.content_hash(a) == K.content_hash(b)


def test_e9_s5_ac1_recall_baja(home_copy):
    p = home_copy.lake / "recon/recon_exceptions.parquet"
    keep = duckdb.sql(
        f"select exception_id from read_parquet('{p}') where type='LATE_PRESENTMENT' limit 1"
    ).fetchall()[0][0]
    _filter_parquet(p, f"not (type='LATE_PRESENTMENT' and exception_id <> '{keep}')")
    c = K.v5_quality(home_copy)
    late = [r for r in c.evidence["by_type"] if r["type"] == "LATE_PRESENTMENT"][0]
    assert c.status == "FAIL" and late["recall"] < 0.95


def _ledger(home, artifacts):
    db = home.state / "agents.db"
    con = sqlite3.connect(db)
    con.execute("create table if not exists tasks (task_id text, agent text, status text, artifacts text)")
    for i, a in enumerate(artifacts):
        con.execute("insert into tasks values (?,?,?,?)", (f"t{i}", "Forja", "done", json.dumps(a)))
    con.commit()
    con.close()


def test_e9_s6_ac1_dijo_y_no_hizo(tmp_home):
    _ledger(tmp_home, [[], [{"kind": "file", "ref": "no/existe.md"}]])
    c = K.v6_agent_claims(tmp_home)
    assert c.status == "FAIL" and len(c.evidence["dijo_que_hizo_y_no_hay_evidencia"]) == 2


def test_e9_s6_ac2_evidencia_valida(tmp_home):
    import hashlib

    f = tmp_home.runs / "x.md"
    f.write_text("hola")
    _ledger(tmp_home, [[{"kind": "file", "ref": "runs/x.md", "sha256": hashlib.sha256(b"hola").hexdigest()}]])
    assert K.v6_agent_claims(tmp_home).status == "PASS"


def test_e9_s7_ac1_programa_fuera_de_tope(tmp_path):
    for p in (REPO / "playbooks/resolved").glob("QuickBite_*.yaml"):
        shutil.copy(p, tmp_path / p.name)
    d = yaml.safe_load((tmp_path / "QuickBite_CO.yaml").read_text())
    d["disclosed_rate_pct"] = 99.0
    (tmp_path / "QuickBite_CO.yaml").write_text(yaml.safe_dump(d))
    c = K.g1_programs(tmp_path)
    assert c.status == "FAIL" and c.evidence["violaciones"][0]["regla"] == "tope de tasa"


def test_e9_s7_ac2_activo_sin_owner(tmp_home):
    d = tmp_home.state / "catalog"
    d.mkdir(parents=True)
    (d / "catalog.json").write_text(
        json.dumps(
            {
                "assets": [
                    {
                        "fqn": "gold.x",
                        "layer": "gold",
                        "owner": None,
                        "description": "d",
                        "glossary_terms": ["t"],
                        "lineage_to_landing": True,
                    }
                ]
            }
        )
    )
    c = K.g2_catalog(tmp_home)
    assert c.status == "FAIL" and c.evidence["faltantes"][0]["falta"] == "owner"


def test_e9_s8_ac1_fail_sale_1(home_copy):
    _filter_parquet(home_copy.lake / "recon/recon_exceptions.parquet", "type <> 'SETTLEMENT_SHORT'")
    rc = juez.main(["--home", str(home_copy.home), "--quick", "--only", "V2"])
    assert rc == 1
    assert (home_copy.runs / "verify/latest.md").exists() and (home_copy.runs / "verify/latest.json").exists()
    assert json.loads((home_copy.runs / "verify/latest.json").read_text())["verdict"] == "FAIL"


def test_e9_s8_ac2_pass_sale_0(home_copy):
    assert juez.main(["--home", str(home_copy.home), "--quick", "--only", "V2", "V3", "V5"]) == 0


def test_e9_s3_iceberg_ids_are_not_pans(tmp_path):
    """Iceberg snapshot ids and epoch-ms timestamps are structural ints; a PAN in a string still counts."""
    import random

    from cardplat.synth.pan import luhn_ok, make_pan

    snap = next(n for n in range(7351442580756399280, 7351442580756399300) if luhn_ok(str(n)))
    paths = get_paths(tmp_path).ensure()
    meta = paths.lake / "iceberg/t/metadata/00001-x.metadata.json"
    meta.parent.mkdir(parents=True)
    doc = {
        "current-snapshot-id": snap,
        "snapshots": [
            {
                "snapshot-id": snap,
                "timestamp-ms": 1798556106961,
                "manifest-list": f"file:///x/metadata/snap-{snap}-0-ab.avro",
            }
        ],
    }
    meta.write_text(json.dumps(doc))
    (paths.runs / "ev.json").write_text(json.dumps({"snapshots": [{"snapshot_id": snap}]}))
    assert K.v3_security(paths).status == "PASS"

    doc["properties"] = {"note": make_pan(random.Random(3))}
    meta.write_text(json.dumps(doc))
    assert K.v3_security(paths).status == "FAIL"


def test_e9_s7_ac3_g3_cuenta_y_nunca_falla(tmp_path):
    terms = tmp_path / "TERMS.md"
    terms.write_text(
        "| Concept | es | en | Code | Not |\n|---|---|---|---|---|\n"
        "| A run | ejecución | run | `run_id` | corrida, run |\n"
        "| An authorization | autorización | authorization | `auth_id` | auth, token (solo) |\n"
    )
    specs = tmp_path / "specs"
    specs.mkdir()
    (specs / "E1-S1-a.md").write_text("# E1-S1 a\nLa corrida diaria termina.\n")
    (specs / "E1-S2-b.md").write_text("# E1-S2 b\nEl campo `run_id` y el token de tarjeta.\n")
    c = K.g3_terms(terms, specs)
    assert c.status == "PASS"
    assert c.evidence["specs_con_palabras_not"] == 1
    assert c.evidence["detalle"] == {"E1-S1-a.md": ["corrida"]}
    assert "token (solo)" in c.evidence["no_verificables_por_texto"]
