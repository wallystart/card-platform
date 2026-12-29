"""The team: eight agents with a name and a role. Each one uses deterministic tools and the gateway to write."""

from __future__ import annotations

import json
from collections import Counter

import duckdb

from cardplat.agents import gateway
from cardplat.agents.runtime import Agent, NeedsHuman, file_artifact, rows_artifact
from cardplat.core.paths import relativize


class Aduana(Agent):
    role = "playbooks"

    def handle(self, kind, payload, task_id):
        from cardplat.playbooks.cli import run as resolve

        out = resolve(payload.get("days", 7))
        from cardplat.core.paths import REPO

        res_dir = REPO / "playbooks" / "resolved"
        arts = [file_artifact(p, REPO) for p in sorted(res_dir.glob("*.yaml"))] + [
            file_artifact(res_dir / "conflicts.json", REPO)
        ]
        conflicts = json.loads((res_dir / "conflicts.json").read_text())
        blocked = []
        for prog, items in conflicts.items():
            blocks = [c for c in items if c["severity"] == "block"]
            if not blocks:
                continue
            text = gateway.complete(
                self.ledger,
                self.name,
                task_id,
                "explicar_conflictos",
                "Explicá en 3 líneas, para un gerente de producto, estos conflictos de un programa de tarjeta y qué "
                f"hay que aprobar (valores sintéticos):\n{json.dumps(blocks, ensure_ascii=False)}",
                fallback=lambda b=blocks: " · ".join(f"{c['code']}: {c['remediation']}" for c in b),
            )["text"]
            self.ledger.propose(self.name, task_id, "programa", prog, 0, text)
            blocked.append(prog)
        result = {"programas": {c: d["programs"] for c, d in out.items()}, "bloqueados": blocked}
        if blocked:
            raise NeedsHuman(
                f"{len(blocked)} programas con conflictos block esperan aprobación humana", arts, result
            )
        return arts, result


class Forja(Agent):
    role = "ingeniero_datos"

    def handle(self, kind, payload, task_id):
        if kind == "ingest":
            from cardplat.ingest.bronze import Ingestor

            ing = Ingestor(self.paths, payload["run_id"])
            counts = {}
            if payload.get("snapshots"):
                counts.update(ing.snapshots())
            counts.update(ing.day(payload["day"]))
            p = self.paths.bronze / "events" / "auth_request" / f"date={payload['day']}" / "data.parquet"
            arts = [rows_artifact(p, self.paths.home, 0)] if p.exists() else []
            arts.append(
                {
                    "kind": "rows",
                    "ref": str(
                        (self.paths.bronze / "entities" / "cards" / "data.parquet").relative_to(
                            self.paths.home
                        )
                    ),
                    "min_rows": 1,
                }
            )
            return arts, counts
        if kind == "dbt_silver":
            from cardplat.transform import build

            r = build(self.paths, "silver")
            failed = [x["name"] for x in r["results"] if x["status"] not in ("success", "pass")]
            if not r["success"]:
                raise RuntimeError(f"dbt falló: {failed}")
            return (
                [rows_artifact(self.paths.silver / "transactions.parquet", self.paths.home)],
                {"nodos": len(r["results"]), "fallidos": failed},
            )
        if kind == "dbt_gold":
            from cardplat.transform import build

            r = build(self.paths, "gold")
            if not r["success"]:
                raise RuntimeError("dbt gold falló")
            golds = sorted(self.paths.gold.glob("*.parquet"))
            return [rows_artifact(g, self.paths.home, 0) for g in golds], {"nodos": len(r["results"])}
        if kind == "dbt_domain":  # models of a domain manifest (domains/<name>.yaml), E10-S2
            from cardplat.transform import build

            name = payload["select"]
            (self.paths.lake / name).mkdir(parents=True, exist_ok=True)  # dbt writes external models here
            r = build(self.paths, name)
            if not r["success"]:
                raise RuntimeError(f"dbt {name} falló")
            outs = sorted((self.paths.lake / name).glob("*.parquet"))
            return [rows_artifact(o, self.paths.home, 0) for o in outs], {"nodos": len(r["results"])}
        raise ValueError(kind)


class Lupa(Agent):
    role = "calidad"

    def handle(self, kind, payload, task_id):
        day = payload["day"]
        dlq = []
        for f in sorted(self.paths.dlq.glob(f"date={day}/*.jsonl")):
            dlq += [json.loads(x) for x in f.read_text().splitlines()]
        by_reason = Counter(d["reason"] for d in dlq)
        alerts_p = self.paths.dlq / "alerts" / f"date={day}.json"
        alerts = json.loads(alerts_p.read_text()) if alerts_p.exists() else []
        dbt_last = self.paths.state / "dbt_build_last.json"
        dbt_failed = []
        if dbt_last.exists():
            dbt_failed = [
                x["name"]
                for x in json.loads(dbt_last.read_text())["results"]
                if x["status"] not in ("success", "pass")
            ]
        result = {"dlq_por_motivo": dict(by_reason), "alertas": len(alerts), "dbt_fallidos": dbt_failed}
        out_dir = self.paths.runs / "days" / day
        out_dir.mkdir(parents=True, exist_ok=True)
        p = out_dir / "lupa_propuesta.md"
        lines = [f"# Lupa — clasificación de calidad {day}", "", "| motivo | n |", "|---|---|"]
        lines += [f"| {k} | {v} |" for k, v in sorted(by_reason.items())] or [
            "| (sin registros en DLQ) | 0 |"
        ]
        if dbt_failed:
            lines += ["", f"Tests dbt fallidos: {dbt_failed}"]
        for a in alerts:
            diff = (
                "```diff\n--- contracts/registry.yaml\n+++ contracts/registry.yaml\n"
                f"-      {a['version']}: {{accepted: false, compatibility: breaking, ...}}\n"
                f"+      # opción A: mapear block_reason → reason en la ingesta y re-ingerir la DLQ\n```"
            )
            lines += [
                "",
                f"## Drift en `{a['contract']}` {a['version']} ({a['count']} eventos)",
                f"Campos inesperados: {a['unexpected_fields']}.",
                "",
                "Propuesta (requiere aprobación; Lupa no corrige datos):",
                diff,
            ]
            self.ledger.propose(
                self.name,
                task_id,
                "contrato",
                f"{a['contract']}-{a['version']}-{day}",
                0,
                f"Drift incompatible {a['contract']} {a['version']}: aprobar mapeo o rechazo",
            )
        p.write_text("\n".join(lines) + "\n")
        arts = [file_artifact(p, self.paths.home)]
        if alerts:
            raise NeedsHuman("drift incompatible: propuesta de mapeo espera aprobación", arts, result)
        return arts, result


class Balanza(Agent):
    role = "conciliador"

    def handle(self, kind, payload, task_id):
        from cardplat.recon.engine import MONETARY, Reconciler, report_md, write

        res = Reconciler(self.paths, payload.get("as_of")).run()
        counts = write(self.paths, res)
        out_dir = self.paths.runs / "days" / res.as_of
        out_dir.mkdir(parents=True, exist_ok=True)
        rp = out_dir / "recon_report.md"
        rp.write_text(report_md(res))
        money = [e for e in res.exceptions if e["type"] in MONETARY and e["status"] == "open"]
        money.sort(key=lambda e: -e["amount_at_risk_usd_minor"])
        for e in money:
            self.ledger.propose(
                self.name,
                task_id,
                "ajuste",
                e["exception_id"],
                e["amount_at_risk_usd_minor"],
                f"{e['type']}: {e['suggested_action']}",
            )
        top = money[:5]
        draft = gateway.complete(
            self.ledger,
            self.name,
            task_id,
            "redactar_propuestas",
            "Redactá para el equipo de operaciones una nota breve priorizando estas excepciones de conciliación por "
            f"monto en riesgo (USD centavos), sin ejecutar nada:\n{json.dumps(top, ensure_ascii=False, default=str)}",
            fallback=lambda: "\n".join(
                f"- {e['exception_id']} {e['type']} USD {e['amount_at_risk_usd_minor'] / 100:,.2f}"
                f" → {e['suggested_action']}"
                for e in top
            ),
        )["text"]
        np = out_dir / "balanza_propuestas.md"
        np.write_text(
            f"# Propuestas de ajuste — corte {res.as_of}\n\nEstado: **pendiente_humano** "
            f"({len(money)} propuestas). Ninguna se ejecutó.\n\n{draft}\n"
        )
        arts = [
            file_artifact(rp, self.paths.home),
            file_artifact(np, self.paths.home),
            rows_artifact(self.paths.lake / "recon" / "recon_transactions.parquet", self.paths.home),
        ]
        arts += [{"kind": "exception", "ref": e["exception_id"]} for e in top]
        result = {
            **counts,
            "propuestas_pendiente_humano": len(money),
            "monto_en_riesgo_usd": round(sum(e["amount_at_risk_usd_minor"] for e in money) / 100, 2),
        }
        if money:
            raise NeedsHuman(f"{len(money)} propuestas de plata esperan decisión humana", arts, result)
        return arts, result


class Mapa(Agent):
    role = "catalogador"

    def handle(self, kind, payload, task_id):
        try:
            from cardplat.catalog.build import build_catalog
        except ImportError:
            build_catalog = None
        if build_catalog:
            cat = build_catalog(self.paths)
            # immutable evidence: snapshot of the day's catalog (catalog.json is rewritten every day and its hash changes)
            snap = self.paths.state / "catalog" / "snapshots" / f"catalog_{payload.get('day', 'manual')}.json"
            snap.parent.mkdir(parents=True, exist_ok=True)
            snap.write_bytes((self.paths.state / "catalog" / "catalog.json").read_bytes())
            orphan = [a["fqn"] for a in cat["assets"] if not a.get("owner")]
            return [file_artifact(snap, self.paths.home)], {
                "activos": len(cat["assets"]),
                "sin_owner": orphan,
            }
        from cardplat.transform import manifest_path

        man = json.loads(manifest_path(self.paths).read_text())
        sin_owner = [
            n["name"]
            for n in man["nodes"].values()
            if n["resource_type"] == "model" and not n.get("config", {}).get("meta", {}).get("owner")
        ]
        p = self.paths.state / "catalog" / "sin_owner.json"
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(json.dumps(sin_owner, indent=2))
        return [file_artifact(p, self.paths.home)], {"sin_owner": sin_owner}


class Brujula(Agent):
    role = "analista"

    def handle(self, kind, payload, task_id):
        day = payload["day"]
        S, R = self.paths.silver, self.paths.lake / "recon"
        metrics = [
            (
                "Autorizaciones aprobadas del día (por moneda)",
                f"select billing_currency, count(*) n, sum(final_billing_amount_minor) monto_minor from "
                f"read_parquet('{S}/transactions.parquet') where auth_date = date '{day}' and auth_status='APPROVED' "
                "group by 1 order by 1",
            ),
            (
                "Excepciones abiertas por tipo",
                f"select type, count(*) n, sum(amount_at_risk_usd_minor)/100.0 usd from "
                f"read_parquet('{R}/recon_exceptions.parquet') where status='open' group by 1 order by 3 desc",
            ),
            (
                "Transacciones conciliadas (SETTLED) / presentadas",
                f"select count(*) filter (where state='SETTLED') settled, count(*) filter (where presentment_id is not "
                f"null) presentadas from read_parquet('{R}/recon_transactions.parquet')",
            ),
        ]
        lines = [
            f"# Resumen diario — {day}",
            "",
            "Cada número viene con el SQL que lo produjo. Datos sintéticos.",
            "",
        ]
        for title, sql in metrics:
            rel = duckdb.sql(sql)
            cols = [d[0] for d in rel.description]
            rows = rel.fetchall()
            lines += [f"## {title}", "", "| " + " | ".join(cols) + " |", "|" + "---|" * len(cols)]
            lines += [
                "| " + " | ".join(f"{v:,.2f}" if isinstance(v, float) else str(v) for v in r) + " |"
                for r in rows
            ]
            lines += ["", "```sql", sql.replace(str(self.paths.home) + "/", ""), "```", ""]
        try:
            from cardplat.metrics.confidence import confidence

            c = confidence(self.paths)
            lines += [
                f"**Confianza del día:** {c['confidence']:.3f} (tests {c['quality_pass_rate']:.3f} × "
                f"conciliado {c['reconciled_rate']:.3f})",
                "",
            ]
        except Exception:  # noqa: BLE001 — the confidence metric arrives in E4-S4
            pass
        try:  # dictionary metrics through the catalog MCP tool (definicion_de_metrica)
            from cardplat.catalog.mcp_server import Server

            mcp = Server(str(self.paths.home))
            lines += [
                "## Métricas del diccionario (vía MCP del catálogo)",
                "",
                "| métrica | valor | confianza | owner |",
                "|---|---|---|---|",
            ]
            for name in ("clientes_activos", "tasa_conciliacion", "monto_en_riesgo_usd"):
                m = mcp.definicion_de_metrica(name)
                if "error" not in m:
                    v = m["value"]
                    lines.append(
                        f"| {m['label']} | {v:,.4f} | {m['confidence']:.3f} | {m['owner']} |"
                        if isinstance(v, float)
                        else f"| {m['label']} | {v} | {m['confidence']:.3f} | {m['owner']} |"
                    )
            lines.append("")
        except Exception as e:  # noqa: BLE001 — no gold/catalog yet (first days)
            self.ledger.event(self.name, "mcp.no_disponible", task_id, level="warn", error=repr(e))
        narrative = gateway.complete(
            self.ledger,
            self.name,
            task_id,
            "resumen_diario",
            "En 2 líneas, resumí para negocio este resumen diario sin agregar números que no estén:\n"
            + "\n".join(lines),
            fallback=lambda: "Resumen generado por reglas: ver tablas; todos los números tienen su SQL.",
        )["text"]
        lines.insert(3, f"> {narrative}\n")
        out = self.paths.runs / "days" / day
        out.mkdir(parents=True, exist_ok=True)
        p = out / "resumen.md"
        p.write_text("\n".join(lines))
        return [file_artifact(p, self.paths.home)], {"metricas": len(metrics)}


class Juez(Agent):
    role = "verificador"

    def handle(self, kind, payload, task_id):
        from cardplat.verifier import checks as K
        from cardplat.verifier.cli import render_md
        from cardplat.verifier.v5_quality import score_precision_only

        checks = [
            K.v2_money(self.paths),
            K.v3_security(self.paths),
            K.v6_agent_claims(self.paths),
            K.g1_programs(),
        ]
        s = score_precision_only(self.paths)
        c5 = K.Check(
            "V5d",
            "Precisión diaria del conciliador (recall se mide al cierre)",
            "PASS" if s["pass"] else "FAIL",
            f"precisión mínima {s['min_precision']:.3f}",
            s,
        )
        checks.append(c5)
        if payload.get("full"):
            checks += [K.v4_idempotency(self.paths), K.v5_quality(self.paths), K.g2_catalog(self.paths)]
        verdict = "FAIL" if any(c.status == "FAIL" for c in checks) else "PASS"
        rep = {"verdict": verdict, "ts": payload.get("day"), "checks": [K.to_dict(c) for c in checks]}
        out = self.paths.runs / "days" / payload["day"]
        out.mkdir(parents=True, exist_ok=True)
        p = out / f"juez_intento{payload.get('attempt', 1)}.md"
        p.write_text(relativize(render_md(rep), self.paths.home))
        self.ledger.verification(
            payload["run_id"],
            payload["day"],
            verdict,
            str(p),
            payload.get("attempt", 1),
            {c.id: c.status for c in checks},
        )
        return [file_artifact(p, self.paths.home)], {
            "verdict": verdict,
            "checks": {c.id: c.status for c in checks},
        }


TEAM = {cls.role: cls for cls in (Aduana, Forja, Lupa, Balanza, Mapa, Brujula, Juez)}
