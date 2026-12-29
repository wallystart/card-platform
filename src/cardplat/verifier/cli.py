"""make verify: runs every check of the Juez and writes runs/verify/<ts>.md + .json. Exit ≠ 0 on FAIL."""

from __future__ import annotations

import argparse
import json
import sys
from datetime import UTC, datetime

from cardplat.core.paths import get_paths, relativize
from cardplat.verifier import checks as K


def run_all(paths, quick: bool = False, only: list[str] | None = None) -> dict:
    plan = [
        ("V1", lambda: K.v1_spec_tests(run_pytest=not quick)),
        ("V2", lambda: K.v2_money(paths)),
        ("V3", lambda: K.v3_security(paths)),
        (
            "V4",
            lambda: (
                K.v4_idempotency(paths) if not quick else K.Check("V4", "Idempotencia", "SKIP", "modo rápido")
            ),
        ),
        ("V5", lambda: K.v5_quality(paths)),
        ("V6", lambda: K.v6_agent_claims(paths)),
        ("G1", K.g1_programs),
        ("G2", lambda: K.g2_catalog(paths)),
        ("G3", K.g3_terms),
    ]
    results = []
    for cid, fn in plan:
        if only and cid not in only:
            continue
        try:
            results.append(fn())
        except Exception as e:  # a check that crashes is a FAIL, not a PASS
            results.append(K.Check(cid, cid, "FAIL", f"el chequeo falló: {e!r}"))
    verdict = "FAIL" if any(r.status == "FAIL" for r in results) else "PASS"
    return {
        "verdict": verdict,
        "ts": datetime.now(UTC).isoformat(timespec="seconds"),
        "checks": [K.to_dict(r) for r in results],
    }


def render_md(rep: dict) -> str:
    icon = {"PASS": "✅", "FAIL": "❌", "SKIP": "⏭️"}
    lines = [
        f"# Veredicto del Juez: **{rep['verdict']}**",
        "",
        f"Generado: {rep['ts']}",
        "",
        "| # | chequeo | estado | resumen |",
        "|---|---|---|---|",
    ]
    for c in rep["checks"]:
        lines.append(f"| {c['id']} | {c['name']} | {icon[c['status']]} {c['status']} | {c['summary']} |")
    for c in rep["checks"]:
        lines += ["", f"## {c['id']} — {c['name']}", "", f"**{c['status']}** · {c['summary']}", ""]
        if c["id"] == "V5" and c["evidence"].get("by_type"):
            lines += [
                "| tipo | verdad | detectadas | TP | FP | FN | precisión | recall |",
                "|---|---|---|---|---|---|---|---|",
            ]
            lines += [
                f"| {r['type']} | {r['truth']} | {r['detected']} | {r['tp']} | {r['fp']} | {r['fn']} | "
                f"{r['precision']:.3f} | {r['recall']:.3f} |"
                for r in c["evidence"]["by_type"]
            ]
        else:
            ev = json.dumps(c["evidence"], indent=2, ensure_ascii=False, default=str)
            lines += ["```json", ev[:4000], "```"]
    return "\n".join(lines) + "\n"


def write_report(paths, rep: dict) -> tuple:
    d = paths.runs / "verify"
    d.mkdir(parents=True, exist_ok=True)
    stamp = rep["ts"].replace(":", "").replace("-", "")
    j, m = d / f"{stamp}.json", d / f"{stamp}.md"
    js = relativize(json.dumps(rep, indent=2, ensure_ascii=False, default=str), paths.home)
    md = relativize(render_md(rep), paths.home)
    for path, text in ((j, js), (m, md), (d / "latest.json", js), (d / "latest.md", md)):
        path.write_text(text)
    return j, m


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(prog="juez")
    ap.add_argument("--home", default=None)
    ap.add_argument("--quick", action="store_true", help="sin pytest ni re-ejecución (V1 estático, V4 skip)")
    ap.add_argument("--only", nargs="*")
    a = ap.parse_args(argv)
    paths = get_paths(a.home)
    rep = run_all(paths, a.quick, a.only)
    j, m = write_report(paths, rep)
    for c in rep["checks"]:
        print(f"{c['id']:3} {c['status']:4}  {c['name']}: {c['summary']}")
    print(f"\nVEREDICTO: {rep['verdict']}  →  {relativize(str(m), paths.home)}")
    return 0 if rep["verdict"] == "PASS" else 1


if __name__ == "__main__":
    sys.exit(main())
