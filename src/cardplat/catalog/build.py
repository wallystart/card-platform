"""Own catalog (E7-S1 fallback / E7-S2): same model as OpenMetadata — assets, owners, domains, glossary, tags and
lineage landing → bronze → silver → gold → metrics → dashboards. Writes state/catalog/catalog.json + index.html."""

from __future__ import annotations

import html
import json
import re
from collections import defaultdict
from datetime import UTC, datetime

import duckdb

from cardplat.core.paths import Paths
from cardplat.ingest import contracts as C

DOMAINS = {
    "Transacciones": {
        "owner": "Forja",
        "description": "Autorizaciones, reversas, presentaciones y gasto con tarjeta.",
    },
    "Fraude": {
        "owner": "Lupa",
        "description": "Bloqueos por fraude y señales de riesgo (reservado para el manifiesto de dominio).",
    },
    "Lending": {
        "owner": "Brújula",
        "description": "Programas, líneas de crédito, cuotas, estados de cuenta y mora.",
    },
    "Operaciones": {"owner": "Lupa", "description": "Acciones de consola/call center y auditoría."},
    "Conciliación": {
        "owner": "Balanza",
        "description": "Conciliación de 3 vías: autorización, red y liquidación fiat/USDC.",
    },
}
OWNERS = ["Atlas", "Aduana", "Forja", "Lupa", "Balanza", "Mapa", "Brújula", "Juez", "Julian"]
GLOSSARY = {
    "cliente activo": "Usuario con al menos una compra aprobada y no reversada en los últimos 30 días al corte y con "
    "su tarjeta no bloqueada. Única definición: macro is_active_customer → gold.dim_customer.",
    "presentación": "Archivo de la red con lo que el comercio efectivamente cobra; puede diferir de la autorización "
    "(propina, FX, parcial) y llegar tarde.",
    "liquidación": "Pago neto por lote y moneda entre la red y el emisor (CSV fiat o transferencia USDC on-chain).",
    "conciliado": "Transacción cuya autorización, presentación y liquidación coinciden (estado SETTLED).",
    "monto en riesgo": "Diferencia de plata abierta en una excepción de conciliación, en moneda y en USD. Siempre "
    "queda en pendiente_humano.",
    "CFT/APR": "Métrica de costo del crédito. APR: tasa nominal anual del cliente; CFT/CAT/CET/EA: métricas locales "
    "con impuestos y cargos (fórmulas sintéticas).",
    "mora": "Días de atraso sobre el pago mínimo; tramos al_dia, 1-30, 31-60, 61-90, 90+.",
    "línea de crédito": "Límite asignado a la cuenta en la moneda del programa.",
    "gasto": "Compras aprobadas no reversadas.",
    "moneda real": "Monto deflactado por el índice de inflación sintético (base primer día).",
    "tipo de cambio": "Unidades de moneda local por USD (oficial y paralelo si hay control cambiario). Sintético.",
    "inflación": "Índice de precios sintético por país.",
    "tokenización": "Reemplazo del PAN por un token HMAC estable antes de bronze; el PAN nunca entra al lakehouse.",
}
METRIC_DASHBOARDS = {
    "tablero_negocio": "apps/board (pestaña Negocio)",
    "tablero_roi": "apps/board (pestaña ROI)",
    "consola_operaciones": "apps/console",
}
DASHBOARD_USES = {
    "tablero_negocio": [
        "metric.clientes_activos",
        "metric.gasto_usd",
        "metric.tasa_aprobacion",
        "metric.tasa_conciliacion",
        "metric.monto_en_riesgo_usd",
        "metric.mora_30_mas",
        "metric.erosion_inflacion_ar",
        "gold.fct_program_kpis",
        "gold.rpt_ar_nominal_vs_real",
        "gold.fct_recon_daily",
    ],
    "tablero_roi": ["recon.recon_exceptions"],
    "consola_operaciones": [
        "silver.cards",
        "silver.transactions",
        "recon.recon_transactions",
        "recon.recon_exceptions",
        "recon.recon_matches",
    ],
}
RECON_UPSTREAM = [
    "silver.transactions",
    "silver.presentments",
    "silver.settlements",
    "silver.usdc_transfers",
    "silver.reversals",
    "silver.fx_rates",
    "bronze._dedupe",
    "landing.ops_event",
]
MONEY = re.compile(r"_(minor|units)$")


def _columns(path) -> list[dict]:
    if not path.exists():
        return []
    rel = duckdb.sql(f"select * from read_parquet('{path}') limit 0")
    out = []
    for c, t in zip(rel.columns, rel.types, strict=True):
        tags = []
        if MONEY.search(c):
            tags.append("financiero")
        if c in ("pan_token", "bin", "last4"):
            tags.append("tokenizado")
        out.append({"name": c, "type": str(t), "tags": tags})
    return out


def build_catalog(paths: Paths) -> dict:
    reg = C.registry()
    assets: dict[str, dict] = {}
    edges: set[tuple[str, str]] = set()

    def add(fqn, layer, **kw):
        assets[fqn] = {
            "fqn": fqn,
            "layer": layer,
            "owner": None,
            "domain": None,
            "description": "",
            "tags": [],
            "glossary_terms": [],
            "columns": [],
            **kw,
        }

    # landing: one asset per contract (events and files)
    for kind in ("events", "files"):
        for name, c in reg[kind].items():
            versions = list(c["versions"])
            sch = C.schema(kind, name, versions[-1])
            pii = c.get("pii") == "pan"
            add(
                f"landing.{name}",
                "landing",
                owner=c["owner"],
                domain=c["domain"],
                description=sch.get("description", ""),
                tags=["PII"] if pii else [],
                glossary_terms=["presentación"]
                if name == "presentment"
                else (["liquidación"] if name in ("settlement", "usdc_transfer") else []),
                columns=[
                    {"name": k, "type": str(v.get("type", "const")), "tags": (["PII"] if k == "pan" else [])}
                    for k, v in sch["properties"].items()
                ],
                contract_versions={v: i["compatibility"] for v, i in c["versions"].items()},
            )
    # bronze
    bronze_map = {"events/" + n: f"landing.{n}" for n in reg["events"]}
    bronze_map.update(
        {
            "presentments": "landing.presentment",
            "settlements": "landing.settlement",
            "usdc_transfers": "landing.usdc_transfer",
            "card_tokens": "landing.card_issuance",
            "credit_positions": "landing.credit_position",
            "entities/users": None,
            "entities/accounts": None,
            "entities/cards": None,
            "entities/merchants": None,
            "reference/fx_rates": None,
            "reference/inflation_index": None,
            "reference/programs": None,
            "_dedupe": "landing.auth_request",
        }
    )
    for bpath, src in bronze_map.items():
        fqn = "bronze." + bpath.replace("/", ".")
        files = sorted((paths.bronze / bpath).glob("**/*.parquet"))
        up = assets.get(src, {}) if src else {}
        add(
            fqn,
            "bronze",
            owner=up.get("owner") or "Forja",
            domain=up.get("domain")
            or (
                "Lending"
                if "credit" in bpath or "programs" in bpath or "accounts" in bpath
                else "Transacciones"
            ),
            description=f"Bronze de {src or bpath}: validado contra contrato, tokenizado y con metadata de ingesta.",
            tags=["tokenizado"] if bpath in ("presentments", "card_tokens") else [],
            columns=_columns(files[0]) if files else [],
        )
        if src:
            edges.add((src, fqn))
        else:  # snapshots and reference data: they come from landing/internal and landing/reference
            ref = f"landing.{bpath.split('/')[-1]}"
            if ref not in assets:
                add(
                    ref,
                    "landing",
                    owner="Forja",
                    domain=assets[fqn]["domain"],
                    description=f"Snapshot/referencia {bpath.split('/')[-1]} (sistema de cuentas / parámetros "
                    "sintéticos).",
                )
            edges.add((ref, fqn))
    assets["bronze._dedupe"]["domain"] = "Conciliación"
    # silver + gold from the dbt manifest
    man = json.loads((paths.state / "dbt_target" / "manifest.json").read_text())
    for n in man["nodes"].values():
        if n["resource_type"] != "model":
            continue
        layer = n["fqn"][1]
        fqn = f"{layer}.{n['name']}"
        meta = n.get("config", {}).get("meta", {}) or n.get("meta", {})
        add(
            fqn,
            layer,
            owner=meta.get("owner"),
            domain=meta.get("domain"),
            description=n.get("description", ""),
            tags=list(n.get("tags", [])),
            glossary_terms=list(meta.get("glossary", [])),
            columns=_columns(paths.lake / layer / f"{n['name']}.parquet"),
            sql=n.get("raw_code", ""),
        )
        for dep in n["depends_on"]["nodes"]:
            if dep.startswith("model."):
                d = man["nodes"][dep]
                edges.add((f"{d['fqn'][1]}.{d['name']}", fqn))
        for b in re.findall(r"bronze\('([^']+)'\)", n.get("raw_code", "")):
            edges.add(("bronze." + b.replace("/", "."), fqn))
        for r in re.findall(r"recon\('([^']+)'\)", n.get("raw_code", "")):
            edges.add((f"recon.{r}", fqn))
    # reconciliation
    for name, desc, terms in (
        (
            "recon_exceptions",
            "Excepciones accionables con monto en riesgo, evidencia y propuesta (pendiente_humano).",
            ["monto en riesgo", "conciliado"],
        ),
        ("recon_transactions", "Estado por transacción (máquina de estados) e historial.", ["conciliado"]),
        ("recon_matches", "Por qué matcheó cada presentación (regla y score).", ["presentación"]),
        ("recon_batches", "Lotes: neto calculado vs informado y confirmación USDC.", ["liquidación"]),
    ):
        fqn = f"recon.{name}"
        add(
            fqn,
            "recon",
            owner="Balanza",
            domain="Conciliación",
            description=desc,
            tags=["financiero"],
            glossary_terms=terms,
            columns=_columns(paths.lake / "recon" / f"{name}.parquet"),
        )
        for u in RECON_UPSTREAM:
            edges.add((u, fqn))
    # metrics
    from cardplat.metrics.confidence import load_dictionary

    for m in load_dictionary():
        fqn = f"metric.{m['name']}"
        add(
            fqn,
            "metric",
            owner=m["owner"],
            domain="Lending" if "mora" in m["name"] else "Transacciones",
            description=m["definition"],
            glossary_terms=["cliente activo"] if "activos" in m["name"] else [],
            sql=m["sql"],
        )
        for layer, t in re.findall(r"\{(gold|silver|recon)\}/(\w+)\.parquet", m["sql"]):
            edges.add((f"{layer}.{t}", fqn))
    for dash, uses in DASHBOARD_USES.items():
        fqn = f"dashboard.{dash}"
        add(
            fqn,
            "dashboard",
            owner="Brújula" if dash != "consola_operaciones" else "Lupa",
            domain="Operaciones",
            description=METRIC_DASHBOARDS[dash],
        )
        for u in uses:
            edges.add((u, fqn))
    # lineage: does it reach landing?
    ups = defaultdict(set)
    downs = defaultdict(set)
    for a, b in edges:
        ups[b].add(a)
        downs[a].add(b)

    def reaches_landing(fqn, seen=None):
        seen = seen or set()
        if fqn.startswith("landing."):
            return True
        return any(reaches_landing(u, seen | {fqn}) for u in ups[fqn] if u not in seen)

    for fqn, a in assets.items():
        a["upstream"] = sorted(ups[fqn])
        a["downstream"] = sorted(downs[fqn])
        a["lineage_to_landing"] = reaches_landing(fqn)
        if (
            any(c["tags"] and "financiero" in c["tags"] for c in a["columns"])
            and "financiero" not in a["tags"]
        ):
            a["tags"].append("financiero")
    domains = dict(DOMAINS)
    for f in sorted(
        (paths.state / "catalog" / "domains").glob("*.json")
    ):  # domains provisioned by a manifest
        d = json.loads(f.read_text())
        domains[d["name"]] = {"owner": d["owner"], "description": d["description"], "manifest": d["manifest"]}
    cat = {
        "generated_at": datetime.now(UTC).isoformat(timespec="seconds"),
        "domains": domains,
        "owners": OWNERS,
        "glossary": GLOSSARY,
        "assets": sorted(assets.values(), key=lambda a: a["fqn"]),
        "lineage": sorted([{"from": a, "to": b} for a, b in edges], key=lambda e: (e["from"], e["to"])),
    }
    out = paths.state / "catalog"
    out.mkdir(parents=True, exist_ok=True)
    (out / "catalog.json").write_text(json.dumps(cat, indent=2, ensure_ascii=False))
    (out / "index.html").write_text(render_html(cat))
    return cat


def render_html(cat: dict) -> str:
    e = html.escape
    rows = []
    for a in cat["assets"]:
        rows.append(
            f"<tr id='{e(a['fqn'])}'><td><b>{e(a['fqn'])}</b><br><small>{e(a['layer'])}</small></td>"
            f"<td>{e(a['owner'] or '⚠ sin owner')}</td><td>{e(a['domain'] or '—')}</td><td>{e(a['description'])}</td>"
            f"<td>{', '.join(e(t) for t in a['glossary_terms'])}</td><td>{' '.join(e(t) for t in a['tags'])}</td>"
            f"<td><small>{'<br>'.join(f'⬅ <a href=#{e(u)}>{e(u)}</a>' for u in a['upstream'])}</small></td>"
            f"<td>{'✅' if a['lineage_to_landing'] else '❌'}</td></tr>"
        )
    gl = "".join(f"<dt>{e(k)}</dt><dd>{e(v)}</dd>" for k, v in cat["glossary"].items())
    dom = "".join(
        f"<li><b>{e(k)}</b> ({e(v['owner'])}): {e(v['description'])}</li>" for k, v in cat["domains"].items()
    )
    return f"""<!DOCTYPE html><html lang="es"><head><meta charset="utf-8"><title>Catálogo — Card Platform</title>
<style>body{{font:14px system-ui;margin:24px;color:#222}}table{{border-collapse:collapse;width:100%}}
td,th{{border-bottom:1px solid #ddd;padding:6px;vertical-align:top;text-align:left}}th{{background:#f5f5f5;position:sticky;top:0}}
dt{{font-weight:600;margin-top:8px}}small{{color:#666}}</style></head><body>
<h1>Catálogo de datos — Card Platform (sintético)</h1>
<p>Generado {e(cat["generated_at"])}. {len(cat["assets"])} activos, {len(cat["lineage"])} aristas de linaje.
Mismo modelo que OpenMetadata: activos, owners, dominios, glosario, tags y linaje.</p>
<h2>Dominios</h2><ul>{dom}</ul><h2>Glosario</h2><dl>{gl}</dl>
<h2>Activos</h2><table><tr><th>activo</th><th>owner</th><th>dominio</th><th>descripción</th><th>glosario</th>
<th>tags</th><th>upstream</th><th>linaje→landing</th></tr>{"".join(rows)}</table></body></html>"""


def impact(paths: Paths, column_fqn: str) -> dict:
    """'If I change this column, what breaks?': models that use the column + everything that depends on them."""
    cat_p = paths.state / "catalog" / "catalog.json"
    cat = json.loads(cat_p.read_text()) if cat_p.exists() else build_catalog(paths)
    assets = {a["fqn"]: a for a in cat["assets"]}
    layer, table, col = column_fqn.split(".", 2)
    fqn = f"{layer}.{table}"
    if fqn not in assets:
        return {"error": f"no existe el activo {fqn}"}
    cols = [c["name"] for c in assets[fqn]["columns"]]
    if col not in cols:
        return {
            "error": f"{fqn} no tiene la columna {col}",
            "sugerencias": [f"{fqn}.{c}" for c in cols if col.split("_")[0] in c or col in c],
        }
    word = re.compile(rf"\b{re.escape(col)}\b")
    direct = [
        d
        for d in assets[fqn]["downstream"]
        if (assets[d].get("sql") and word.search(assets[d]["sql"])) or assets[d]["layer"] in ("recon",)
    ]
    seen, frontier = set(direct), list(direct)
    while frontier:
        cur = frontier.pop()
        for d in assets[cur]["downstream"]:
            if d not in seen:
                seen.add(d)
                frontier.append(d)
    by_layer = defaultdict(list)
    for d in sorted(seen):
        by_layer[assets[d]["layer"]].append({"fqn": d, "owner": assets[d]["owner"]})
    return {
        "columna": column_fqn,
        "usan_la_columna_directo": sorted(direct),
        "impacto_total": len(seen),
        "por_capa": dict(by_layer),
        "owners_a_avisar": sorted({assets[d]["owner"] for d in seen if assets[d]["owner"]}),
    }
