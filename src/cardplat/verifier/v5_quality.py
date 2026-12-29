"""V5: conciliator precision and recall per anomaly type against lake/_truth (only the Juez reads the truth).

Per truth type t with expected exception E(t):
- recall    = truths of t that got E(t) / truths of t
- precision = hits / (hits + false alarms of E(t)); a false alarm is an E(t) exception on an entity that no truth
  explains. If several types expect the same E, a false alarm counts against all of them (conservative).
The 12 types of E2-S7 have a threshold (AC-1 of E5-S4). The ambiguous types of E2-S8 are reported with their real
number and the confusion matrix, without a threshold: the right answer is to abstain, and the number measures how well
it abstains. With `presentment_links.parquet` it also counts definitive matches against the wrong authorization: one is
enough for FAIL (E9-S5 AC-4).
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
    # E5-S7 timing case: the increment arrives after the presentment; the conciliator waits and resolves it
    "incremental_after_midnight": "LATE_INCREMENT",
}
GATED = set(list(TRUTH_TO_EXC)[:12])
# Not the expected exception (it does not count for recall) but not a false alarm either (it counts for precision):
# past the tolerance, an FX difference goes to a human as unexplained.
ALSO_VALID = {
    "fx_tolerance_edge": {"AMOUNT_MISMATCH_UNEXPLAINED"},
    # a same-day tip on a ride waits as LATE_INCREMENT until the increment window closes (E5-S7)
    "amount_mismatch_tip": {"LATE_INCREMENT"},
}
PRECISION_MIN, RECALL_MIN = 0.98, 0.95
DEFINITIVE = ("exact", "tip", "fx", "unexplained", "duplicate", "pending_increment")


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
    links = _links(paths, exc)
    if links is not None:  # a definitive match against the wrong authorization is a FAIL (E9-S5 AC-4)
        ok &= links["matches_equivocados"] == 0
    return {
        "pass": ok,
        "by_type": rows,
        "other_exception_types": other,
        "links": links,
        "thresholds": {"precision": PRECISION_MIN, "recall": RECALL_MIN, "aplican_a": sorted(GATED)},
    }


# During the week, an authorization whose late presentment has not arrived yet is, correctly, an open MISSING.
DAILY_EQUIV = {"MISSING_PRESENTMENT": {"missing_presentment", "late_presentment"}}
# ... and so is the authorization of a late_out_of_window presentment (its id is in the truth detail)
DAILY_AUTHS_FROM_DETAIL = {"MISSING_PRESENTMENT": {"late_out_of_window"}}


def score_precision_only(paths: Paths) -> dict:
    """Daily check: everything the conciliator flags must be a real anomaly (recall is measured at the close)."""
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
