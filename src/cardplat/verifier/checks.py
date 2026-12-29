"""Juez: independent, read-only checks. Each one returns PASS/FAIL/SKIP + evidence. It fixes nothing."""

from __future__ import annotations

import hashlib
import json
import re
import sqlite3
import subprocess
import sys
import tempfile
import xml.etree.ElementTree as ET
from dataclasses import asdict, dataclass, field
from pathlib import Path

import duckdb

from cardplat.core.paths import REPO, Paths, get_paths
from cardplat.synth.pan import find_pans

EMAIL_RE = re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}")
DOC_RE = re.compile(r"\b(?:DNI|CPF|CURP|RUT)[:\s]*[\d.\-]{7,14}\b|\b\d{3}\.\d{3}\.\d{3}-\d{2}\b")


@dataclass
class Check:
    id: str
    name: str
    status: str = "PASS"  # PASS | FAIL | SKIP
    summary: str = ""
    evidence: dict = field(default_factory=dict)

    def fail(self, summary: str, **ev) -> Check:
        self.status, self.summary = "FAIL", summary
        self.evidence.update(ev)
        return self


def _rows(sql: str) -> list[dict]:
    rel = duckdb.sql(sql)
    cols = [d[0] for d in rel.description]
    return [dict(zip(cols, r, strict=True)) for r in rel.fetchall()]


# ---------------------------------------------------------------------- V1 spec ↔ tests
def v1_spec_tests(
    run_pytest: bool = True,
    junit: Path | None = None,
    specs_dir: Path | None = None,
    tests_dir: Path | None = None,
) -> Check:
    c = Check("V1", "Spec ↔ tests")
    specs = {}
    specs_dir, tests_dir = specs_dir or REPO / "specs", tests_dir or REPO / "tests"
    for p in sorted(specs_dir.glob("E*-S*-*.md")):
        sid = "-".join(p.stem.split("-")[:2])
        acs = sorted(set(re.findall(r"\*\*AC-(\d+)\*\*", p.read_text())), key=int)
        specs[sid] = acs
    test_src = "\n".join(p.read_text() for p in tests_dir.glob("test_*.py"))
    names = set(re.findall(r"def (test_\w+)", test_src))
    missing, mapping = [], {}
    for sid, acs in specs.items():
        prefix = sid.lower().replace("-", "_")
        for ac in acs:
            hits = sorted(n for n in names if n.startswith(f"test_{prefix}_ac{ac}"))
            mapping[f"{sid}/AC-{ac}"] = hits
            if not hits:
                missing.append(f"{sid}/AC-{ac}")
    c.evidence.update(specs=len(specs), acceptance_criteria=len(mapping), sin_test=missing)
    failed = []
    if run_pytest:
        junit = junit or Path(tempfile.mkdtemp()) / "junit.xml"
        r = subprocess.run(
            [sys.executable, "-m", "pytest", "-q", "-p", "no:cacheprovider", f"--junitxml={junit}"],
            cwd=REPO,
            capture_output=True,
            text=True,
        )
        tree = ET.parse(junit)
        total = 0
        for tc in tree.iter("testcase"):
            total += 1
            if tc.find("failure") is not None or tc.find("error") is not None:
                failed.append(tc.get("name"))
        c.evidence.update(
            tests=total,
            failed=failed,
            pytest_rc=r.returncode,
            pytest_tail=r.stdout.strip().splitlines()[-1:] if r.stdout else [],
        )
    if missing or failed:
        return c.fail(f"{len(missing)} AC sin test, {len(failed)} tests rojos")
    c.summary = f"{len(mapping)} AC de {len(specs)} specs con test; " + (
        f"{c.evidence.get('tests')} tests en verde" if run_pytest else "pytest no ejecutado"
    )
    return c


# ---------------------------------------------------------------------- V2 conservation of money
def v2_money(paths: Paths) -> Check:
    c = Check("V2", "Conservación del dinero")
    S, R = paths.silver, paths.lake / "recon"
    if not (R / "recon_exceptions.parquet").exists():
        c.status, c.summary = "SKIP", "no hay conciliación"
        return c
    exc = f"read_parquet('{R}/recon_exceptions.parquet')"
    problems = []
    # (0) hard rule 2: every money column (*_minor / *_units) is an integer in silver, gold and recon
    for p in [*S.glob("*.parquet"), *paths.gold.glob("*.parquet"), *R.glob("*.parquet")]:
        rel = duckdb.sql(f"select * from read_parquet('{p}') limit 0")
        for col, typ in zip(rel.columns, rel.types, strict=True):
            if col.endswith(("_minor", "_units")) and str(typ) not in ("BIGINT", "INTEGER", "HUGEINT"):
                problems.append(
                    {"ecuacion": "0.dinero_entero", "tabla": p.name, "columna": col, "tipo": str(typ)}
                )
    # (A) authorization side: approved − reversed = presented + pending + expired + ambiguous, per currency and day
    a = _rows(f"""
        with t as (select * from read_parquet('{R}/recon_transactions.parquet'))
        select billing_currency cur, auth_date d,
          sum(billing_amount_minor) filter (where state not in ('DECLINED','REVERSED')) approved_net,
          sum(billing_amount_minor) filter (where presentment_id is not null) presented,
          sum(billing_amount_minor) filter (where state = 'AUTHORIZED') pending,
          sum(billing_amount_minor) filter (where state = 'EXPIRED_AUTH') expired,
          sum(billing_amount_minor) filter (where state = 'EXCEPTION_AMBIGUOUS' and presentment_id is null) ambiguous
        from t group by 1, 2 order by 1, 2""")
    exp = {
        r["e"]: r["amt"]
        for r in _rows(
            f"select entity_id e, amount_at_risk_minor amt from {exc} "
            "where type='MISSING_PRESENTMENT' and status='open'"
        )
    }
    expired_by = _rows(f"""select t.billing_currency cur, t.auth_date d, sum(t.billing_amount_minor) amt
        from read_parquet('{R}/recon_transactions.parquet') t where state='EXPIRED_AUTH' group by 1,2""")
    for r in a:
        lhs = r["approved_net"] or 0
        rhs = (r["presented"] or 0) + (r["pending"] or 0) + (r["expired"] or 0) + (r["ambiguous"] or 0)
        if lhs != rhs:
            problems.append({"ecuacion": "A", "moneda": r["cur"], "dia": str(r["d"]), "lhs": lhs, "rhs": rhs})
    expired_total = sum(x["amt"] for x in expired_by)
    if expired_total != sum(exp.values()):
        problems.append(
            {
                "ecuacion": "A.vencidas_explicadas",
                "vencido": expired_total,
                "excepciones_missing": sum(exp.values()),
            }
        )
    # (A') every ambiguous authorization is a candidate of an open AMBIGUOUS exception (waits for a human)
    amb_auths = {
        r["a"]
        for r in _rows(
            f"select auth_id a from read_parquet('{R}/recon_transactions.parquet') "
            "where state='EXCEPTION_AMBIGUOUS' and presentment_id is null"
        )
    }
    amb_cands = set()
    for r in _rows(f"select evidence from {exc} where type='AMBIGUOUS' and status='open'"):
        amb_cands.update(json.loads(r["evidence"]).get("candidatos", []))
    if amb_auths - amb_cands:
        problems.append(
            {"ecuacion": "A.ambiguas_explicadas", "sin_excepcion": sorted(amb_auths - amb_cands)[:5]}
        )
    # (B) presented (network) = matched authorized + explained differences + orphans + duplicates + ambiguous
    b = _rows(f"""
        with p as (select * from read_parquet('{S}/presentments.parquet')),
        m as (select * from read_parquet('{R}/recon_matches.parquet')),
        t as (select auth_id, billing_amount_minor amt from read_parquet('{R}/recon_transactions.parquet')),
        e as (select presentment_id, type, amount_at_risk_minor amt from {exc} where presentment_id is not null),
        x as (
          select p.billing_currency cur, p.presentment_date d, p.billing_amount_minor pres,
            case when m.outcome in ('exact','tip','fx','unexplained','pending_increment') then t.amt else 0 end matched_auth,
            case when m.outcome in ('tip','fx','unexplained','pending_increment') then
                 p.billing_amount_minor - t.amt else 0 end delta,
            coalesce((select sum(amt) from e where e.presentment_id = p.presentment_id
                      and e.type in ('AMOUNT_MISMATCH_TIP','AMOUNT_MISMATCH_FX','AMOUNT_MISMATCH_UNEXPLAINED',
                                     'LATE_INCREMENT')), 0) exc_delta,
            case when m.outcome = 'orphan' then p.billing_amount_minor else 0 end orphan,
            case when m.outcome = 'duplicate' then p.billing_amount_minor else 0 end dup,
            case when m.outcome = 'ambiguous' then p.billing_amount_minor else 0 end amb,
            coalesce((select sum(amt) from e where e.presentment_id = p.presentment_id
                      and e.type = 'AMBIGUOUS'), 0) exc_amb
          from p left join m using (presentment_id) left join t on t.auth_id = m.auth_id)
        select cur, d, sum(pres) pres, sum(matched_auth) matched, sum(delta) delta, sum(abs(delta)) absdelta,
               sum(exc_delta) exc_delta, sum(orphan) orphan, sum(dup) dup, sum(amb) amb, sum(exc_amb) exc_amb
        from x group by 1,2 order by 1,2""")
    for r in b:
        rhs = r["matched"] + r["delta"] + r["orphan"] + r["dup"] + r["amb"]
        if r["pres"] != rhs or r["absdelta"] != r["exc_delta"] or r["amb"] != r["exc_amb"]:
            problems.append(
                {
                    "ecuacion": "B",
                    "moneda": r["cur"],
                    "dia": str(r["d"]),
                    "presentado": r["pres"],
                    "explicado": rhs,
                    "dif_explicada_por_excepciones": r["exc_delta"],
                    "dif_calculada": r["absdelta"],
                    "ambiguo": r["amb"],
                    "ambiguo_en_excepciones": r["exc_amb"],
                }
            )
    # (C) settled = presented net of fees − shortfalls + surpluses (per batch)
    cb = _rows(f"""
        with bt as (select * from read_parquet('{R}/recon_batches.parquet')),
        e as (select batch_id, type, amount_at_risk_minor amt from {exc}
              where type in ('SETTLEMENT_SHORT','SETTLEMENT_OVER','SETTLEMENT_MISSING'))
        select bt.batch_id, bt.currency, bt.expected_net_minor exp, bt.reported_net_minor rep,
          coalesce((select sum(amt) from e where e.batch_id=bt.batch_id and type='SETTLEMENT_SHORT'),0) short,
          coalesce((select sum(amt) from e where e.batch_id=bt.batch_id and type='SETTLEMENT_OVER'),0) over_,
          coalesce((select count(*) from e where e.batch_id=bt.batch_id and type='SETTLEMENT_MISSING'),0) miss,
          bt.status, bt.rail, bt.usdc_units, bt.usdc_status
        from bt""")
    usdc_exc = {
        r["b"]: r["t"]
        for r in _rows(
            f"select batch_id b, type t from {exc} where type in ('USDC_MISSING','USDC_AMOUNT_DIFF')"
        )
    }
    for r in cb:
        if r["rep"] is None:
            if not r["miss"] and r["status"] != "PENDING_SETTLEMENT":
                problems.append(
                    {"ecuacion": "C", "lote": r["batch_id"], "motivo": "sin liquidación ni excepción"}
                )
            continue
        if r["rep"] != r["exp"] - r["short"] + r["over_"]:
            problems.append(
                {
                    "ecuacion": "C",
                    "lote": r["batch_id"],
                    "esperado": r["exp"],
                    "reportado": r["rep"],
                    "short": r["short"],
                    "over": r["over_"],
                }
            )
        if r["rail"] == "usdc":
            ok_units = r["usdc_units"] == r["rep"] * 10_000
            if (
                not ok_units
                and r["batch_id"] not in usdc_exc
                and r["usdc_status"] != "AWAITING_USDC_CONFIRMATION"
            ):
                problems.append(
                    {
                        "ecuacion": "D",
                        "lote": r["batch_id"],
                        "usdc_units": r["usdc_units"],
                        "neto": r["rep"],
                        "motivo": "USDC sin excepción que lo explique",
                    }
                )
    c.evidence.update(dias_moneda_A=len(a), dias_moneda_B=len(b), lotes=len(cb), problemas=problems[:20])
    if problems:
        return c.fail(f"{len(problems)} diferencias de plata sin explicar")
    c.summary = (
        f"cierra en {len(a)} (moneda, día) de autorizaciones, {len(b)} de presentaciones y {len(cb)} lotes; "
        "toda diferencia tiene excepción"
    )
    return c


# ---------------------------------------------------------------------- V3 data security
# Structural integers that are not data: Iceberg snapshot ids (random 63-bit) and epoch-ms timestamps (13 digits).
# Each one passes Luhn with ~10% probability, so scanning them makes V3 flaky.
STRUCTURAL_INT_KEY_RE = re.compile(r"(^|[-_])(snapshot[-_]id|ms)$")
# Iceberg manifest-list paths embed the snapshot id: .../snap-<id>-<attempt>-<uuid>.avro
ICEBERG_SNAP_PATH_RE = re.compile(r"snap-\d+-")


def _strip_structural_ints(node, key: str = ""):
    if isinstance(node, dict):
        return {k: _strip_structural_ints(v, k) for k, v in node.items()}
    if isinstance(node, list):
        return [_strip_structural_ints(v, key) for v in node]
    if isinstance(node, int) and not isinstance(node, bool) and STRUCTURAL_INT_KEY_RE.search(key):
        return None
    if isinstance(node, str):
        return ICEBERG_SNAP_PATH_RE.sub("snap-", node)
    return node


def _json_text(raw: str) -> str:
    """JSON as text for the scanner, without structural ids/timestamps. Not JSON: the raw text."""
    try:
        return json.dumps(_strip_structural_ints(json.loads(raw)), ensure_ascii=False)
    except ValueError:
        return raw


def _texts(path: Path):
    if path.suffix == ".parquet":
        import pyarrow.parquet as pq

        t = pq.read_table(path)
        for col in t.column_names:
            if str(t.schema.field(col).type) in ("string", "large_string"):
                yield f"{path}:{col}", "\n".join(v for v in t.column(col).to_pylist() if v)
    elif path.suffix in (".db", ".sqlite"):
        con = sqlite3.connect(path)
        for (tbl,) in con.execute("select name from sqlite_master where type='table'"):
            rows = con.execute(f"select * from {tbl}").fetchall()
            yield f"{path}:{tbl}", "\n".join(" ".join(str(v) for v in r) for r in rows)
        con.close()
    elif path.suffix == ".json":
        yield str(path), _json_text(path.read_text(errors="ignore"))
    elif path.suffix == ".jsonl":
        lines = path.read_text(errors="ignore").splitlines()
        yield str(path), "\n".join(_json_text(line) for line in lines)
    elif path.suffix in (".csv", ".md", ".log", ".txt", ".yaml", ".yml"):
        yield str(path), path.read_text(errors="ignore")


def v3_security(paths: Paths) -> Check:
    c = Check("V3", "Seguridad del dato (PAN/PII)")
    roots = [paths.lake, paths.runs, paths.state]
    hits, scanned = [], 0
    for root in roots:
        if not root.exists():
            continue
        for p in root.rglob("*"):
            if not p.is_file():
                continue
            rel = p.relative_to(paths.home).parts
            if rel[:3] == ("lake", "landing", "network"):
                continue  # the only zone with test PANs (simulates the network's PCI perimeter)
            if p.name == "vault.db":
                continue  # the vault stores no PAN, but it is the perimeter: excluded on purpose
            for where, text in _texts(p):
                scanned += 1
                pans = find_pans(text)
                emails = EMAIL_RE.findall(text)
                docs = DOC_RE.findall(text)
                if pans or emails or docs:
                    hits.append(
                        {"donde": where, "pan": len(pans), "email": len(emails), "documento": len(docs)}
                    )
    c.evidence.update(objetos_escaneados=scanned, hallazgos=hits[:20])
    if hits:
        return c.fail(f"{len(hits)} objetos con PAN/PII")
    c.summary = f"0 PAN/PII en {scanned} objetos (lake fuera de la zona de red, runs, state, ledger)"
    return c


# ---------------------------------------------------------------------- V4 idempotencia
def content_hash(path: Path) -> str:
    rel = duckdb.sql(f"select * from read_parquet('{path}')")
    cols = [d[0] for d in rel.description if d[0] not in ("_ingested_at", "_run_id", "_source")]
    if not cols:
        return "empty"
    sel = ", ".join(f'"{c}"' for c in cols)
    rows = duckdb.sql(f"select {sel} from read_parquet('{path}') order by all").fetchall()
    h = hashlib.sha256()
    for r in rows:
        h.update(repr(r).encode())
    return h.hexdigest()


def layer_hashes(paths: Paths) -> dict:
    out = {}
    for d in (paths.gold, paths.lake / "recon", paths.silver):
        for p in sorted(d.glob("*.parquet")):
            out[f"{d.name}/{p.name}"] = content_hash(p)
    return out


def v4_idempotency(paths: Paths) -> Check:
    c = Check("V4", "Idempotencia y reproducibilidad")
    cfg_p = paths.landing / "reference" / "synth_config.json"
    if not cfg_p.exists():
        c.status, c.summary = "SKIP", "no hay corrida previa"
        return c
    cfg = json.loads(cfg_p.read_text())
    original = layer_hashes(paths)
    with tempfile.TemporaryDirectory(prefix="juez-v4-") as tmp:
        r = subprocess.run(
            [
                sys.executable,
                "-m",
                "cardplat.cli",
                "--home",
                tmp,
                "run",
                "--seed",
                str(cfg["seed"]),
                "--start",
                cfg["start"],
                "--days",
                str(cfg["days"]),
                "--users",
                str(cfg["users"]),
                "--scenario",
                cfg.get("scenario", "base"),
                "--run-id",
                "juez-v4",
                "--ops-inputs",  # operator actions: external inputs that are replayed too
                str(paths.home),
            ],
            cwd=REPO,
            capture_output=True,
            text=True,
        )
        if r.returncode != 0:
            return c.fail("la re-ejecución falló", stderr=r.stderr[-2000:])
        again = layer_hashes(get_paths(tmp))
    diff = sorted(k for k in set(original) | set(again) if original.get(k) != again.get(k))
    c.evidence.update(tablas=len(original), distintas=diff, semilla=cfg["seed"])
    if diff:
        return c.fail(f"{len(diff)} tablas cambian al re-ejecutar con la misma semilla")
    c.summary = f"{len(original)} tablas (gold, recon, silver) con hash de contenido idéntico al re-ejecutar"
    return c


# ---------------------------------------------------------------------- V5 conciliator quality
def v5_quality(paths: Paths) -> Check:
    from cardplat.verifier.v5_quality import score

    c = Check("V5", "Calidad del conciliador (precisión/recall vs verdad)")
    if not (paths.lake / "recon" / "recon_exceptions.parquet").exists():
        c.status, c.summary = "SKIP", "no hay conciliación"
        return c
    s = score(paths)
    c.evidence.update(s)
    if not s["pass"]:
        bad = [r["type"] for r in s["by_type"] if r["pass"] is False]
        wrong = (s.get("links") or {}).get("matches_equivocados", 0)
        return c.fail(f"tipos bajo umbral: {bad}; emparejamientos equivocados: {wrong}")
    gated = [r for r in s["by_type"] if r["gated"]]
    minp = min(r["precision"] for r in gated)
    minr = min(r["recall"] for r in gated)
    c.summary = f"{len(gated)} tipos; precisión mínima {minp:.3f}, recall mínimo {minr:.3f}"
    amb = [r for r in s["by_type"] if not r["gated"]]
    if amb:
        c.summary += "; informativos (sin umbral): " + ", ".join(
            f"{r['truth_type']} P={r['precision']:.3f} R={r['recall']:.3f}" for r in amb
        )
    if s.get("links"):
        c.summary += f"; matches equivocados: {s['links']['matches_equivocados']}"
    return c


# ---------------------------------------------------------------------- V6 agent claims
def _artifact_ok(a: dict, paths: Paths) -> tuple[bool, str]:
    kind, ref = a.get("kind"), a.get("ref", "")
    if kind == "file":
        p = (paths.home / ref) if not Path(ref).is_absolute() else Path(ref)
        if not p.exists():
            p = REPO / ref
        if not p.exists():
            return False, "archivo inexistente"
        if a.get("sha256") and hashlib.sha256(p.read_bytes()).hexdigest() != a["sha256"]:
            return False, "hash distinto"
        return True, ""
    if kind == "rows":
        p = paths.home / ref
        if not p.exists():
            return False, "tabla inexistente"
        n = duckdb.sql(f"select count(*) from read_parquet('{p}')").fetchall()[0][0]
        return (n >= a.get("min_rows", 1)), f"{n} filas"
    if kind == "commit":
        r = subprocess.run(["git", "cat-file", "-e", f"{ref}^{{commit}}"], cwd=REPO, capture_output=True)
        return r.returncode == 0, "commit inexistente" if r.returncode else ""
    if kind == "test":
        names = "\n".join(p.read_text() for p in (REPO / "tests").glob("test_*.py"))
        return f"def {ref}(" in names, "test inexistente"
    if kind == "exception":
        p = paths.lake / "recon" / "recon_exceptions.parquet"
        if not p.exists():
            return False, "sin excepciones"
        n = duckdb.sql(f"select count(*) from read_parquet('{p}') where exception_id = '{ref}'").fetchall()[
            0
        ][0]
        return n == 1, "excepción inexistente"
    return False, f"tipo de artefacto desconocido: {kind}"


def v6_agent_claims(paths: Paths) -> Check:
    c = Check("V6", "Afirmaciones de agentes")
    db = paths.state / "agents.db"
    if not db.exists():
        c.status, c.summary = "SKIP", "no hay ledger de agentes todavía"
        return c
    con = sqlite3.connect(db)
    con.row_factory = sqlite3.Row
    tasks = con.execute("select task_id, agent, status, artifacts from tasks where status='done'").fetchall()
    con.close()
    no_evidence = []
    for t in tasks:
        arts = json.loads(t["artifacts"] or "[]")
        if not arts:
            no_evidence.append(
                {"task": t["task_id"], "agent": t["agent"], "motivo": "done sin artefactos declarados"}
            )
            continue
        for a in arts:
            ok, why = _artifact_ok(a, paths)
            if not ok:
                no_evidence.append({"task": t["task_id"], "agent": t["agent"], "artefacto": a, "motivo": why})
    c.evidence.update(tareas_done=len(tasks), dijo_que_hizo_y_no_hay_evidencia=no_evidence[:30])
    if no_evidence:
        return c.fail(f"{len(no_evidence)} afirmaciones sin evidencia")
    c.summary = f"{len(tasks)} tareas done, todas con artefactos verificables"
    return c


# ---------------------------------------------------------------------- Gobierno
def g1_programs(resolved_dir: Path | None = None) -> Check:
    from cardplat.playbooks.models import load_markets
    from cardplat.playbooks.resolver import load_resolved

    c = Check("G1", "Configuraciones de programa válidas contra reglas de mercado")
    markets = load_markets()
    progs = load_resolved(resolved_dir) if resolved_dir else load_resolved()
    bad = []
    for p in progs.values():
        m = markets[p.market]
        if m.max_rate_cap_pct is not None and p.disclosed_rate_pct > m.max_rate_cap_pct:
            bad.append({"programa": p.program_id, "regla": "tope de tasa"})
        if p.kyc_level < m.kyc_level_required:
            bad.append({"programa": p.program_id, "regla": "KYC"})
        if p.billing_currency != m.currency:
            bad.append({"programa": p.program_id, "regla": "moneda de facturación"})
        if p.settlement_rail != m.settlement:
            bad.append({"programa": p.program_id, "regla": "rail de liquidación"})
        if p.cost_disclosure_metric != m.cost_disclosure_metric:
            bad.append({"programa": p.program_id, "regla": "métrica de costo"})
        if p.installments_max > (m.installments.max if m.installments.allowed else 1):
            bad.append({"programa": p.program_id, "regla": "cuotas"})
    c.evidence.update(
        programas=len(progs),
        violaciones=bad,
        bloqueados_pendientes_humano=[p.program_id for p in progs.values() if p.status == "blocked"],
    )
    if not progs:
        c.status, c.summary = "SKIP", "no hay programas resueltos"
        return c
    if bad:
        return c.fail(f"{len(bad)} violaciones de reglas de mercado")
    c.summary = f"{len(progs)} programas cumplen tope, KYC, moneda, rail, métrica y cuotas de su mercado"
    return c


def g2_catalog(paths: Paths) -> Check:
    c = Check("G2", "Catálogo completo (owner, descripción, glosario, linaje)")
    cat = paths.state / "catalog" / "catalog.json"
    if not cat.exists():
        c.status, c.summary = "SKIP", "catálogo no generado todavía"
        return c
    data = json.loads(cat.read_text())
    gaps = []
    for a in data["assets"]:
        if a["layer"] != "gold":
            continue
        for k in ("owner", "description", "glossary_terms", "lineage_to_landing"):
            if not a.get(k):
                gaps.append({"activo": a["fqn"], "falta": k})
    c.evidence.update(activos_gold=sum(a["layer"] == "gold" for a in data["assets"]), faltantes=gaps)
    if gaps:
        return c.fail(f"{len(gaps)} faltantes en activos gold")
    c.summary = (
        f"{c.evidence['activos_gold']} activos gold con owner, descripción, glosario y linaje hasta landing"
    )
    return c


def to_dict(c: Check) -> dict:
    return asdict(c)


# ---------------------------------------------------------------------- G3 terms (RB-100)
NOT_QUALIFIER_RE = re.compile(r"\((?:solo|sola|en la prosa)\)")


def _not_words(terms_path: Path) -> tuple[list[str], list[str]]:
    """Words of the column "Not" of TERMS.md: (checkable as text, not checkable as text).

    An entry with a qualifier, such as "token (solo)" or "anomalía (para lo que marca el conciliador)", forbids one use of
    the word, not every use: a text search cannot tell them apart, so it is reported as not checkable. So is a word that
    is the term of another concept."""
    rows = [r for r in terms_path.read_text().splitlines() if r.startswith("|") and not r.startswith("|---")]
    header = [c.strip() for c in rows[0].strip("|").split("|")]
    col, es = header.index("Not"), header.index("es")
    cells = [[c.strip() for c in r.strip("|").split("|")] for r in rows[1:]]
    terms = {re.sub(r"`", "", r[es]).lower() for r in cells}
    words, unchecked = [], []
    for r in cells:
        for w in re.split(r",(?![^(]*\))", r[col]):
            w = w.strip()
            if not w or w == "—":
                continue
            plain = re.sub(r'^"([^"]+)"$', r"\1", w).lower()
            if NOT_QUALIFIER_RE.search(w) or "(" in w or '"' in plain or " para " in f" {plain} ":
                unchecked.append(w)  # qualified: forbids one use of the word, not every use
            elif plain in terms:
                unchecked.append(w)  # the word is the term of another concept
            else:
                words.append(plain)
    return sorted(set(words)), sorted(set(unchecked))


def _prose(text: str) -> str:
    """Spec text without code blocks and inline code: identifiers are not prose."""
    text = re.sub(r"```.*?```", " ", text, flags=re.S)
    return re.sub(r"`[^`]*`", " ", text).lower()


def g3_terms(terms_path: Path | None = None, specs_dir: Path | None = None) -> Check:
    """Governance, not meaning: counts the specs that use a word of the column "Not" of TERMS.md. Never FAIL."""
    c = Check("G3", "Términos (RB-100): specs con palabras de la columna Not de TERMS.md")
    terms_path, specs_dir = terms_path or REPO / "TERMS.md", specs_dir or REPO / "specs"
    if not terms_path.exists():
        c.status, c.summary = "SKIP", "no hay TERMS.md"
        return c
    words, unchecked = _not_words(terms_path)
    specs = sorted(specs_dir.glob("E*-S*-*.md"))
    found = {}
    for p in specs:
        prose = _prose(p.read_text())
        hits = sorted(w for w in words if re.search(rf"(?<!\w){re.escape(w)}(?!\w)", prose))
        if hits:
            found[p.name] = hits
    c.evidence.update(
        specs=len(specs),
        specs_con_palabras_not=len(found),
        detalle=found,
        palabras_verificadas=len(words),
        no_verificables_por_texto=unchecked,
    )
    c.summary = (
        f"{len(found)} de {len(specs)} specs usan una palabra de la columna Not "
        f"({len(words)} palabras verificadas, {len(unchecked)} no verificables por texto); informativo, nunca FAIL"
    )
    return c
