"""Carga el catálogo propio en OpenMetadata (E7-S2) por REST: dominios, glosario, clasificación, owners, tablas por capa,
métricas y linaje. Idempotente (PUT = create-or-update). Uso: túnel `ssh -L 18585:localhost:8585 gilbert -N` y
`python -m cardplat.catalog.openmetadata --url http://localhost:18585`."""

from __future__ import annotations

import argparse
import base64
import json
import os
import re
import sys

import httpx

from cardplat.core.paths import get_paths

SERVICE, DB = "cardplat_lake", "lake"
TYPE_MAP = {
    "VARCHAR": "STRING",
    "BIGINT": "BIGINT",
    "INTEGER": "INT",
    "DOUBLE": "DOUBLE",
    "BOOLEAN": "BOOLEAN",
    "DATE": "DATE",
    "TIMESTAMP": "TIMESTAMP",
    "HUGEINT": "BIGINT",
    "FLOAT": "FLOAT",
}
JSON_TYPE_MAP = {"string": "STRING", "integer": "BIGINT", "number": "DOUBLE", "boolean": "BOOLEAN"}


def _slug(s: str) -> str:
    return re.sub(
        r"[^A-Za-z0-9_\-]",
        "-",
        s.replace("ú", "u")
        .replace("ó", "o")
        .replace("á", "a")
        .replace("é", "e")
        .replace("í", "i")
        .replace("ñ", "n"),
    )


class OM:
    def __init__(self, url: str, email: str, password: str):
        self.c = httpx.Client(base_url=url.rstrip("/") + "/api/v1", timeout=30)
        r = self.c.post(
            "/users/login", json={"email": email, "password": base64.b64encode(password.encode()).decode()}
        )
        r.raise_for_status()
        self.c.headers["Authorization"] = f"Bearer {r.json()['accessToken']}"
        self.errors: list[dict] = []
        self.created: dict[str, int] = {}

    def put(self, path: str, body: dict, kind: str) -> dict | None:
        r = self.c.put(path, json=body)
        if r.status_code >= 300:
            self.errors.append(
                {"kind": kind, "name": body.get("name"), "status": r.status_code, "msg": r.text[:300]}
            )
            return None
        self.created[kind] = self.created.get(kind, 0) + 1
        try:
            return r.json()
        except ValueError:  # /lineage responde 200 sin cuerpo
            return {}

    def get(self, path: str) -> dict | None:
        r = self.c.get(path)
        return r.json() if r.status_code == 200 else None


def load(url: str, email: str, password: str) -> dict:
    paths = get_paths(os.environ.get("CARDPLAT_HOME"))
    cat = json.loads((paths.state / "catalog" / "catalog.json").read_text())
    om = OM(url, email, password)
    # owners: un usuario por agente + Julian (sintéticos, sin emails reales)
    users = {}
    for o in cat["owners"]:
        u = om.put(
            "/users",
            {
                "name": _slug(o).lower(),
                "displayName": o,
                "email": f"{_slug(o).lower()}@cardplat.local",
                "description": "Agente del equipo de datos" if o != "Julian" else "Data Architect",
            },
            "user",
        )
        if u:
            users[o] = u["id"]
    # dominios
    for name, d in cat["domains"].items():
        body = {
            "name": _slug(name),
            "displayName": name,
            "description": d["description"],
            "domainType": "Aggregate",
        }
        if d["owner"] in users:
            body["owners"] = [{"id": users[d["owner"]], "type": "user"}]
        om.put("/domains", body, "domain")
    # glosario
    om.put(
        "/glossaries",
        {
            "name": "CardPlat",
            "displayName": "Glosario Card Platform",
            "description": "Definiciones únicas del negocio (sintético).",
        },
        "glossary",
    )
    gterm = {}
    for term, desc in cat["glossary"].items():
        t = om.put(
            "/glossaryTerms",
            {"glossary": "CardPlat", "name": _slug(term), "displayName": term, "description": desc},
            "glossaryTerm",
        )
        if t:
            gterm[term] = t["fullyQualifiedName"]
    # clasificación
    om.put(
        "/classifications",
        {"name": "CardPlat", "description": "Clasificación de datos del proyecto"},
        "classification",
    )
    for tag, desc in (
        ("PII", "Contiene datos personales o PAN (solo zona de red)."),
        ("tokenizado", "PAN reemplazado por token HMAC."),
        ("financiero", "Montos en unidad mínima + ISO 4217."),
        ("sintetico", "Parámetro sintético."),
    ):
        om.put("/tags", {"classification": "CardPlat", "name": tag, "description": desc}, "tag")
    # servicio, base y esquemas por capa
    om.put(
        "/services/databaseServices",
        {
            "name": SERVICE,
            "serviceType": "CustomDatabase",
            "description": "Lake local (DuckDB + Parquet) del proyecto.",
            "connection": {"config": {"type": "CustomDatabase", "sourcePythonClass": "cardplat.catalog"}},
        },
        "databaseService",
    )
    om.put(
        "/databases",
        {"name": DB, "service": SERVICE, "description": "landing → bronze → silver → gold"},
        "database",
    )
    layers = sorted(
        {a["layer"] for a in cat["assets"] if a["layer"] in ("landing", "bronze", "silver", "gold", "recon")}
    )
    for layer in layers:
        om.put("/databaseSchemas", {"name": layer, "database": f"{SERVICE}.{DB}"}, "databaseSchema")
    ids: dict[str, str] = {}
    for a in cat["assets"]:
        if a["layer"] not in layers:
            continue
        cols = []
        for c in a["columns"] or [{"name": "payload", "type": "VARCHAR", "tags": []}]:
            t = str(c["type"]).upper().strip('"')
            dt = TYPE_MAP.get(t) or JSON_TYPE_MAP.get(c["type"].strip("'[]\""), "STRING")
            col = {"name": c["name"], "dataType": dt, "dataTypeDisplay": t.lower()}
            ctags = [{"tagFQN": f"CardPlat.{x}", "source": "Classification"} for x in c.get("tags", [])]
            if ctags:
                col["tags"] = ctags
            cols.append(col)
        tags = [
            {"tagFQN": f"CardPlat.{x}", "source": "Classification"}
            for x in a["tags"]
            if x in ("PII", "tokenizado", "financiero", "sintetico")
        ]
        tags += [{"tagFQN": gterm[g], "source": "Glossary"} for g in a["glossary_terms"] if g in gterm]
        name = a["fqn"].split(".", 1)[1]
        body = {
            "name": name,
            "databaseSchema": f"{SERVICE}.{DB}.{a['layer']}",
            "columns": cols,
            "description": a["description"] or f"{a['layer']} {name}",
            "tags": tags,
            "tableType": "External",
        }
        if a["owner"] in users:
            body["owners"] = [{"id": users[a["owner"]], "type": "user"}]
        if a["domain"]:
            body["domains"] = [_slug(a["domain"])]
        t = om.put("/tables", body, "table")
        if t is None and body.get("domains"):  # versiones viejas usan `domain` singular
            body["domain"] = body.pop("domains")[0]
            om.errors.pop()
            t = om.put("/tables", body, "table")
        if t:
            ids[a["fqn"]] = t["id"]
    # métricas (entidad Metric de OpenMetadata)
    metric_ids = {}
    for a in cat["assets"]:
        if a["layer"] != "metric":
            continue
        body = {
            "name": a["fqn"].split(".", 1)[1],
            "description": a["description"],
            "metricExpression": {"language": "SQL", "code": a.get("sql", "")},
        }
        if a["owner"] in users:
            body["owners"] = [{"id": users[a["owner"]], "type": "user"}]
        m = om.put("/metrics", body, "metric")
        if m:
            metric_ids[a["fqn"]] = m["id"]
    # linaje
    for e in cat["lineage"]:
        src = ids.get(e["from"])
        dst = ids.get(e["to"]) or metric_ids.get(e["to"])
        if not (src and dst):
            continue
        dtype = "metric" if e["to"] in metric_ids else "table"
        om.put(
            "/lineage",
            {"edge": {"fromEntity": {"id": src, "type": "table"}, "toEntity": {"id": dst, "type": dtype}}},
            "lineage",
        )
    # comprobación: activos gold con owner, descripción, glosario y linaje hacia arriba
    checks = []
    for a in cat["assets"]:
        if a["layer"] != "gold" or a["fqn"] not in ids:
            continue
        t = om.get(f"/tables/{ids[a['fqn']]}?fields=owners,tags,domains")
        fqn = f"{SERVICE}.{DB}.gold.{a['fqn'].split('.', 1)[1]}"
        lin = om.get(f"/lineage/getLineage?fqn={fqn}&type=table&upstreamDepth=8&downstreamDepth=0") or {}
        nodes = lin.get("nodes", {})
        up_names = set(nodes) if isinstance(nodes, dict) else {n.get("fullyQualifiedName", "") for n in nodes}
        checks.append(
            {
                "table": a["fqn"],
                "owner": bool(t and t.get("owners")),
                "description": bool(t and t.get("description")),
                "glossary": any(x.get("source") == "Glossary" for x in (t or {}).get("tags", [])),
                "lineage_to_landing": any(".landing." in n for n in up_names),
            }
        )
    return {
        "created": om.created,
        "errors": om.errors[:20],
        "n_errors": len(om.errors),
        "gold_checks": checks,
    }


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--url", default=os.environ.get("OM_URL", "http://localhost:18585"))
    ap.add_argument("--email", default=os.environ.get("OM_EMAIL", "admin@open-metadata.org"))
    ap.add_argument("--password", default=os.environ.get("OM_PASSWORD", "admin"))
    a = ap.parse_args(argv)
    r = load(a.url, a.email, a.password)
    print(json.dumps(r, indent=2, ensure_ascii=False))
    ok = all(all(v for k, v in c.items() if k != "table") for c in r["gold_checks"]) and r["gold_checks"]
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
