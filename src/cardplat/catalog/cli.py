"""make catalog / make impact COL=capa.tabla.columna"""

from __future__ import annotations

import argparse
import json
import sys

from cardplat.catalog.build import build_catalog, impact
from cardplat.core.paths import get_paths


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--home", default=None)
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("build")
    im = sub.add_parser("impact")
    im.add_argument("col")
    a = ap.parse_args(argv)
    p = get_paths(a.home)
    if a.cmd == "build":
        cat = build_catalog(p)
        gold = [x for x in cat["assets"] if x["layer"] == "gold"]
        print(
            json.dumps(
                {
                    "activos": len(cat["assets"]),
                    "aristas": len(cat["lineage"]),
                    "gold": len(gold),
                    "html": str(p.state / "catalog" / "index.html"),
                },
                ensure_ascii=False,
            )
        )
        return 0
    r = impact(p, a.col)
    print(json.dumps(r, indent=2, ensure_ascii=False))
    return 1 if "error" in r else 0


if __name__ == "__main__":
    sys.exit(main())
