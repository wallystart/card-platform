"""V5: precisión y recall del conciliador por tipo de anomalía contra lake/_truth (solo el verificador lee la verdad).

Por tipo de verdad t con excepción esperada E(t):
- recall    = verdades de t que recibieron E(t) / verdades de t
- precisión = aciertos / (aciertos + falsas alarmas de E(t)); una falsa alarma es una excepción E(t) sobre una entidad
  que ninguna verdad explica. Si varios tipos esperan la misma E, la falsa alarma cuenta contra todos (conservador).
Los 12 tipos de E2-S7 tienen umbral (AC-1 de E5-S4). Los ambiguos de E2-S8 se reportan con su número real y la
matriz de confusión, sin umbral: la respuesta correcta es abstenerse y lo que se mide es cuánto se abstiene bien.
Además, con `presentment_links.parquet`, cuenta los matches definitivos contra la autorización equivocada.
"""

from __future__ import annotations

import json
from collections import Counter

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
    # E2-S8 ambiguous cases
    "ambiguous_twin_purchase": "AMBIGUOUS",
    "ambiguous_partial_presentments": "AMBIGUOUS",
    "ambiguous_multi_candidate": "AMBIGUOUS",
    "late_out_of_window": "AMBIGUOUS",
    "fx_tolerance_edge": "AMOUNT_MISMATCH_FX",  # the true cause is FX, on both sides of the tolerance
}
GATED = set(list(TRUTH_TO_EXC)[:12])
# Not the expected exception (it does not count for recall) but not a false alarm either (it counts for precision):
# past the tolerance, an FX difference goes to a human as unexplained.
ALSO_VALID = {"fx_tolerance_edge": {"AMOUNT_MISMATCH_UNEXPLAINED"}}
PRECISION_MIN, RECALL_MIN = 0.98, 0.95
DEFINITIVE = ("exact", "tip", "fx", "unexplained", "duplicate")


def _load(paths: Paths):
    tp = paths.truth / "anomalies.parquet"
    cols = [d[0] for d in duckdb.sql(f"select * from read_parquet('{tp}') limit 0").description]
    detail = "detail" if "detail" in cols else "''"
    truth = duckdb.sql(f"select type, entity_id, {detail} from read_parquet('{tp}')").fetchall()
    exc = duckdb.sql(
        f"select type, entity_id, evidence from read_parquet('{paths.lake}/recon/recon_exceptions.parquet')"
    ).fetchall()
    return truth, exc


def _sets(truth, exc):
    T: dict[str, set] = {}
    for typ, ent, _ in truth:
        T.setdefault(typ, set()).add(ent)
    D: dict[str, set] = {}
    by_entity: dict[str, set] = {}
    for typ, ent, _ in exc:
        D.setdefault(typ, set()).add(ent)
        by_entity.setdefault(ent, set()).add(typ)
    valid: dict[str, set] = {}
    for t, ents in T.items():
        for e in {TRUTH_TO_EXC.get(t, "")} | ALSO_VALID.get(t, set()):
            valid.setdefault(e, set()).update(ents)
    return T, D, by_entity, valid


def _links(paths: Paths, exc) -> dict | None:
    lp = paths.truth / "presentment_links.parquet"
    if not lp.exists():
        return None
    true = dict(duckdb.sql(f"select presentment_id, auth_id from read_parquet('{lp}')").fetchall())
    rows = duckdb.sql(
        f"select presentment_id, auth_id, outcome from read_parquet('{paths.lake}/recon/recon_matches.parquet')"
    ).fetchall()
    definitive = [(p, a) for p, a, o in rows if o in DEFINITIVE]
    wrong = [(p, a, true.get(p)) for p, a in definitive if true.get(p) != a]
    amb = [(ent, json.loads(ev or "{}")) for typ, ent, ev in exc if typ == "AMBIGUOUS"]
    with_true = sum(1 for p, ev in amb if true.get(p) in ev.get("candidatos", []))
    return {
        "matches_definitivos": len(definitive),
        "matches_equivocados": len(wrong),
        "ejemplos_equivocados": [{"presentment_id": p, "match": a, "verdad": t} for p, a, t in wrong[:5]],
        "ambiguas": len(amb),
        "ambiguas_con_la_autorizacion_verdadera_entre_candidatos": with_true,
    }


def score(paths: Paths) -> dict:
    truth, exc = _load(paths)
    T, D, by_entity, valid = _sets(truth, exc)
    rows, ok = [], True
    for t, E in TRUTH_TO_EXC.items():
        ents = T.get(t, set())
        if t not in GATED and not ents:
            continue  # data generated before E2-S8
        det = D.get(E, set())
        tp = len(ents & det)
        fp = len(det - valid.get(E, set()))
        p = tp / (tp + fp) if (tp + fp) else (1.0 if not ents else 0.0)
        r = tp / len(ents) if ents else 1.0
        gated = t in GATED
        passed = (p >= PRECISION_MIN and r >= RECALL_MIN) if gated else None
        if gated:
            ok &= passed
        landed = Counter("+".join(sorted(by_entity.get(x, set()))) or "sin excepción" for x in ents)
        rows.append(
            {
                "type": E if gated else f"{E} ({t})",
                "truth_type": t,
                "truth": len(ents),
                "detected": len(det),
                "tp": tp,
                "fp": fp,
                "fn": len(ents) - tp,
                "precision": round(p, 4),
                "recall": round(r, 4),
                "gated": gated,
                "pass": passed,
                "clasificadas_como": dict(sorted(landed.items())),
            }
        )
    other = {
        E: {"n": len(D[E]), "explicadas_por_la_verdad": len(D[E] & valid.get(E, set()))}
        for E in sorted(set(D) - set(TRUTH_TO_EXC.values()))
    }
    return {
        "pass": ok,
        "by_type": rows,
        "other_exception_types": other,
        "links": _links(paths, exc),
        "thresholds": {"precision": PRECISION_MIN, "recall": RECALL_MIN, "aplican_a": sorted(GATED)},
    }


# Durante la semana una autorización con presentación tardía todavía no llegada es, correctamente, MISSING abierta.
DAILY_EQUIV = {"MISSING_PRESENTMENT": {"missing_presentment", "late_presentment"}}
# ... and so is the authorization of a late_out_of_window presentment (its id is in the truth detail)
DAILY_AUTHS_FROM_DETAIL = {"MISSING_PRESENTMENT": {"late_out_of_window"}}


def score_precision_only(paths: Paths) -> dict:
    """Chequeo diario: todo lo que el conciliador marca debe ser una anomalía real (el recall se mide al cierre)."""
    truth, exc = _load(paths)
    T, D, _, valid = _sets(truth, exc)
    lp = paths.truth / "presentment_links.parquet"
    true = dict(duckdb.sql(f"select * from read_parquet('{lp}')").fetchall()) if lp.exists() else {}
    rows, ok = [], True
    for E, ents in sorted(D.items()):
        v = set(valid.get(E, set()))
        for t in DAILY_EQUIV.get(E, set()):
            v |= T.get(t, set())
        for typ, _, detail in truth:
            if typ in DAILY_AUTHS_FROM_DETAIL.get(E, set()) and detail:
                v.update(json.loads(detail).get("auth_ids", []))
        if E == "AMBIGUOUS" and true:
            # an ambiguous flag says "one of these": it is right when the true authorization is a candidate, and
            # only then (injected or not). During the week a presentment can be ambiguous until the other candidate
            # gets its own presentment.
            v = {
                ent
                for typ, ent, ev in exc
                if typ == E and true.get(ent) in json.loads(ev or "{}").get("candidatos", [])
            }
        tp = len(ents & v)
        p = tp / len(ents) if ents else 1.0
        ok &= p >= PRECISION_MIN
        rows.append({"type": E, "detected": len(ents), "tp": tp, "precision": round(p, 4)})
    return {"pass": ok, "by_type": rows, "min_precision": min((r["precision"] for r in rows), default=1.0)}
