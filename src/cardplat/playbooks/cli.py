"""make playbooks: resolves QuickBite in each country, writes the conflicts and the scenario diffs."""

from __future__ import annotations

import json
import sys

from cardplat.playbooks.models import load_clients, load_markets
from cardplat.playbooks.resolver import resolve_all, write_resolutions
from cardplat.playbooks.scenarios import write_scenario_diffs


def run(days: int = 7) -> dict:
    markets = load_markets()
    out = {}
    for client in load_clients().values():
        res = resolve_all(client, markets)
        conflicts = write_resolutions(res)
        diffs = write_scenario_diffs(client, markets, days)
        out[client.client] = {
            "programs": {
                k: {
                    "status": r.config.status,
                    "market": r.config.market,
                    "billing_currency": r.config.billing_currency,
                    "rail": r.config.settlement_rail,
                    "conflicts": r.config.conflicts,
                }
                for k, r in res.items()
            },
            "n_conflicts": sum(len(v) for v in conflicts.values()),
            "scenario_diffs": {k: len(v["diffs"]) for k, v in diffs.items()},
        }
    return out


if __name__ == "__main__":
    print(json.dumps(run(int(sys.argv[1]) if len(sys.argv) > 1 else 7), indent=2, ensure_ascii=False))
