"""Runs the conciliator of another git revision (default: main) and the current one on the same lake, and
compares them against the truth: definitive matches, wrong matches, and where each ambiguous anomaly landed.

    uv run python scripts/recon_before_after.py [--home DIR] [--rev main]

Reads lake/_truth, so it is a verifier-side tool: the conciliator never runs it.
"""

from __future__ import annotations

import argparse
import importlib.util
import json
import subprocess
import sys
import tempfile
from collections import Counter, defaultdict
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO / "src"))

import duckdb  # noqa: E402

from cardplat.core.paths import get_paths  # noqa: E402
from cardplat.recon import engine as current  # noqa: E402
from cardplat.synth.generator import AMBIGUOUS_TYPES  # noqa: E402

DEFINITIVE = ("exact", "tip", "fx", "unexplained", "duplicate")


def load_engine(rev: str, tmp: Path):
    src = subprocess.run(
        ["git", "show", f"{rev}:src/cardplat/recon/engine.py"],
        cwd=REPO,
        capture_output=True,
        text=True,
        check=True,
    ).stdout
    p = tmp / "engine_rev.py"
    p.write_text(src)
    spec = importlib.util.spec_from_file_location("engine_rev", p)
    mod = importlib.util.module_from_spec(spec)
    sys.modules["engine_rev"] = mod
    spec.loader.exec_module(mod)
    return mod


def summary(name: str, mod, paths) -> dict:
    true = dict(
        duckdb.sql(
            f"select presentment_id, auth_id from read_parquet('{paths.truth}/presentment_links.parquet')"
        ).fetchall()
    )
    truth = duckdb.sql(
        f"select type, entity_id from read_parquet('{paths.truth}/anomalies.parquet')"
    ).fetchall()
    amb = {e: t for t, e in truth if t in AMBIGUOUS_TYPES}
    r = mod.Reconciler(paths).run()
    definitive = [m for m in r.matches if m["outcome"] in DEFINITIVE]
    wrong = [m for m in definitive if true.get(m["presentment_id"]) != m["auth_id"]]
    by_entity = defaultdict(set)
    for e in r.exceptions:
        by_entity[e["entity_id"]].add(e["type"])
    landed = Counter((t, "+".join(sorted(by_entity.get(e, set()))) or "no exception") for e, t in amb.items())
    return {
        "version": name,
        "definitive_matches": len(definitive),
        "wrong_matches": len(wrong),
        "wrong_matches_by_truth_type": dict(Counter(amb.get(m["presentment_id"], "normal") for m in wrong)),
        "exceptions_by_type": dict(sorted(Counter(e["type"] for e in r.exceptions).items())),
        "ambiguous_anomalies_landed_as": {f"{t} -> {x}": n for (t, x), n in sorted(landed.items())},
    }


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--home", default=None)
    ap.add_argument("--rev", default="main")
    a = ap.parse_args(argv)
    paths = get_paths(a.home)
    with tempfile.TemporaryDirectory() as tmp:
        before = load_engine(a.rev, Path(tmp))
        out = [summary(f"before ({a.rev})", before, paths), summary("now", current, paths)]
    print(json.dumps(out, indent=1, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
