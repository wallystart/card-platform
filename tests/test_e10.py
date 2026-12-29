import ast
import json

import yaml

from cardplat.catalog.build import build_catalog
from cardplat.core.paths import REPO
from cardplat.platform.domains import DomainManifest, provision
from cardplat.transform import build


def test_e10_s3_ac1_manifiesto_provisiona_todo(tmp_home, tmp_path):
    m = DomainManifest.model_validate(yaml.safe_load((REPO / "domains/fraude.yaml").read_text()))
    r = provision(m, tmp_home, dbt_models=tmp_path / "models", dags=tmp_path / "dags")
    assert (tmp_home.lake / "fraude").is_dir()
    assert (tmp_path / "models/fraude/fraude_bloqueos_diarios.sql").exists()
    sch = yaml.safe_load((tmp_path / "models/fraude/schema.yml").read_text())
    assert all(x["config"]["meta"]["owner"] == "Lupa" and x["columns"] for x in sch["models"])
    ast.parse((tmp_path / "dags/dominio_fraude.py").read_text())
    entry = json.loads((tmp_home.state / "catalog/domains/fraude.json").read_text())
    assert entry["owner"] == "Lupa" and len(r["created"]) >= 6


def test_e10_s3_ac2_dominio_construye_y_se_cataloga(pipeline_home):
    provision(
        DomainManifest.model_validate(yaml.safe_load((REPO / "domains/fraude.yaml").read_text())),
        pipeline_home,
        dags=pipeline_home.state / "dags",
    )
    r = build(pipeline_home, "fraude")
    assert r["success"]
    assert (pipeline_home.lake / "fraude" / "fraude_bloqueos_diarios.parquet").exists()
    cat = build_catalog(pipeline_home)
    a = {x["fqn"]: x for x in cat["assets"]}["fraude.fraude_bloqueos_diarios"]
    assert a["owner"] == "Lupa" and a["domain"] == "Fraude" and a["lineage_to_landing"]
    assert cat["domains"]["Fraude"]["manifest"] == "domains/fraude.yaml"
