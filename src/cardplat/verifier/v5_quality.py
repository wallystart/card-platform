"""V5: precisión y recall del conciliador por tipo de anomalía contra lake/_truth (solo el verificador lee la verdad)."""

from __future__ import annotations

import duckdb

from cardplat.core.paths import Paths

TRUTH_TO_EXC = {
    "missing_presentment": "MISSING_PRESENTMENT",
    "orphan_presentment": "ORPHAN_PRESENTMENT",
    "amount_mismatch_tip": "AMOUNT_MISMATCH_TIP",
    "amount_mismatch_fx": "AMOUNT_MISMATCH_FX",
    "duplicate_presentment": "DUPLICATE_PRESENTMENT",
    "late_presentment": "LATE_PRESENTMENT",
    "reversal_without_auth": "REVERSAL_WITHOUT_AUTH",
    "settlement_short": "SETTLEMENT_SHORT",
    "usdc_missing": "USDC_MISSING",
    "usdc_amount_diff": "USDC_AMOUNT_DIFF",
    "cross_region_duplicate_event": "CROSS_REGION_DUPLICATE_EVENT",
    "schema_drift": "SCHEMA_DRIFT",
}
PRECISION_MIN, RECALL_MIN = 0.98, 0.95


def score(paths: Paths) -> dict:
    truth = duckdb.sql(
        f"select type, entity_id from read_parquet('{paths.truth}/anomalies.parquet')"
    ).fetchall()
    exc = duckdb.sql(
        f"select type, entity_id from read_parquet('{paths.lake}/recon/recon_exceptions.parquet')"
    ).fetchall()
    t_by, e_by = {}, {}
    for typ, ent in truth:
        t_by.setdefault(TRUTH_TO_EXC[typ], set()).add(ent)
    for typ, ent in exc:
        e_by.setdefault(typ, set()).add(ent)
    rows, ok = [], True
    for typ in sorted(set(TRUTH_TO_EXC.values())):
        t, e = t_by.get(typ, set()), e_by.get(typ, set())
        tp = len(t & e)
        p = tp / len(e) if e else (1.0 if not t else 0.0)
        r = tp / len(t) if t else 1.0
        passed = p >= PRECISION_MIN and r >= RECALL_MIN
        ok &= passed
        rows.append(
            {
                "type": typ,
                "truth": len(t),
                "detected": len(e),
                "tp": tp,
                "fp": len(e - t),
                "fn": len(t - e),
                "precision": round(p, 4),
                "recall": round(r, 4),
                "pass": passed,
            }
        )
    extra = sorted(set(e_by) - set(TRUTH_TO_EXC.values()))
    return {
        "pass": ok,
        "by_type": rows,
        "other_exception_types": {k: len(e_by[k]) for k in extra},
        "thresholds": {"precision": PRECISION_MIN, "recall": RECALL_MIN},
    }


# Durante la semana una autorización con presentación tardía todavía no llegada es, correctamente, MISSING abierta.
DAILY_EQUIV = {"MISSING_PRESENTMENT": {"missing_presentment", "late_presentment"}}


def score_precision_only(paths: Paths) -> dict:
    """Chequeo diario: todo lo que el conciliador marca debe ser una anomalía real (el recall se mide al cierre)."""
    truth = duckdb.sql(
        f"select type, entity_id from read_parquet('{paths.truth}/anomalies.parquet')"
    ).fetchall()
    exc = duckdb.sql(
        f"select type, entity_id from read_parquet('{paths.lake}/recon/recon_exceptions.parquet')"
    ).fetchall()
    by_truth: dict[str, set] = {}
    for typ, ent in truth:
        by_truth.setdefault(typ, set()).add(ent)
    inv = {v: k for k, v in TRUTH_TO_EXC.items()}
    e_by: dict[str, set] = {}
    for typ, ent in exc:
        e_by.setdefault(typ, set()).add(ent)
    rows, ok = [], True
    for typ, ents in sorted(e_by.items()):
        allowed_types = DAILY_EQUIV.get(typ, {inv.get(typ, "")})
        valid = set().union(*(by_truth.get(t, set()) for t in allowed_types))
        tp = len(ents & valid)
        p = tp / len(ents) if ents else 1.0
        ok &= p >= PRECISION_MIN
        rows.append({"type": typ, "detected": len(ents), "tp": tp, "precision": round(p, 4)})
    return {"pass": ok, "by_type": rows, "min_precision": min((r["precision"] for r in rows), default=1.0)}
