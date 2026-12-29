"""Escenarios: cambian parámetros de mercado en el tiempo. Generan la serie diaria de FX e inflación (sintética)."""

from __future__ import annotations

import json
import random
from datetime import date, timedelta
from pathlib import Path

import yaml
from pydantic import BaseModel, ConfigDict

from cardplat.core.paths import REPO
from cardplat.playbooks.models import PLAYBOOKS, ClientPlaybook, MarketPlaybook
from cardplat.playbooks.resolver import resolve_all

SCENARIOS = REPO / "scenarios"


class Change(BaseModel):
    model_config = ConfigDict(extra="forbid")
    day: int  # offset desde la fecha de inicio (0 = primer día)
    market: str
    set: dict = {}
    mul: dict = {}


class Scenario(BaseModel):
    model_config = ConfigDict(extra="forbid")
    name: str
    description: str
    changes: list[Change] = []


BASE = Scenario(name="base", description="Sin cambios: parámetros de los playbooks de mercado.")


def load_scenario(name: str) -> Scenario:
    if name == "base":
        return BASE
    return Scenario.model_validate(yaml.safe_load((SCENARIOS / f"{name}.yaml").read_text()))


def list_scenarios() -> list[str]:
    return ["base"] + sorted(p.stem for p in SCENARIOS.glob("*.yaml"))


def _apply(m: MarketPlaybook, ch: Change) -> MarketPlaybook:
    d = m.model_dump()
    for path, val in ch.set.items():
        *parents, leaf = path.split(".")
        tgt = d
        for p in parents:
            tgt = tgt[p]
        tgt[leaf] = val
    for path, factor in ch.mul.items():
        *parents, leaf = path.split(".")
        tgt = d
        for p in parents:
            tgt = tgt[p]
        tgt[leaf] = round(tgt[leaf] * factor, 6)
    return MarketPlaybook.model_validate(d)


def markets_at(markets: dict[str, MarketPlaybook], sc: Scenario, day: int) -> dict[str, MarketPlaybook]:
    out = dict(markets)
    for ch in sorted(sc.changes, key=lambda c: c.day):
        if ch.day <= day:
            out[ch.market] = _apply(out[ch.market], ch)
    return out


def fx_and_inflation(
    markets: dict[str, MarketPlaybook], sc: Scenario, start: str, days: int, seed: int
) -> tuple[list[dict], list[dict]]:
    """Serie diaria por moneda. Libre: caminata aleatoria. Controlado: crawling peg a la inflación + paralelo."""
    rng = random.Random(f"fx-{seed}-{sc.name}")
    d0 = date.fromisoformat(start)
    fx_rows, infl_rows = [], []
    level: dict[str, float] = {}
    index: dict[str, float] = {}
    for i in range(days):
        ms = markets_at(markets, sc, i)
        prev = markets_at(markets, sc, i - 1) if i else ms
        day = (d0 + timedelta(days=i)).isoformat()
        for cc, m in sorted(ms.items()):
            if cc == "GLOBAL":
                continue
            fx = m.fx_regime
            base = fx.official_rate if fx.type == "controlled" and fx.official_rate else fx.usd_rate
            pfx = prev[cc].fx_regime
            pbase = pfx.official_rate if pfx.type == "controlled" and pfx.official_rate else pfx.usd_rate
            if (
                cc not in level or abs(base - pbase) > 1e-9
            ):  # salto de parámetro (devaluación, cambio de régimen)
                level[cc] = base
            elif fx.type == "controlled":
                level[cc] *= 1 + m.inflation_monthly_pct / 100 / 30
            else:
                level[cc] *= 1 + rng.gauss(0, 0.004)
            parallel = (
                level[cc] * (1 + (fx.parallel_spread_pct or 0) / 100)
                if fx.type == "controlled"
                else level[cc]
            )
            fx_rows.append(
                {
                    "date": day,
                    "currency": m.currency,
                    "country": cc,
                    "regime": fx.type,
                    "official_rate": round(level[cc], 6),
                    "parallel_rate": round(parallel, 6),
                    "surcharge_pct": fx.foreign_purchase_surcharge_pct or 0.0,
                    "synthetic": True,
                }
            )
            index[cc] = index.get(cc, 100.0) * ((1 + m.inflation_monthly_pct / 100) ** (1 / 30))
            infl_rows.append(
                {
                    "date": day,
                    "country": cc,
                    "currency": m.currency,
                    "monthly_pct": m.inflation_monthly_pct,
                    "index": round(index[cc], 6),
                    "synthetic": True,
                }
            )
        fx_rows.append(
            {
                "date": day,
                "currency": "USD",
                "country": "GLOBAL",
                "regime": "free",
                "official_rate": 1.0,
                "parallel_rate": 1.0,
                "surcharge_pct": 0.0,
                "synthetic": True,
            }
        )
    return fx_rows, infl_rows


def scenario_diff(
    client: ClientPlaybook, markets: dict[str, MarketPlaybook], sc: Scenario, days: int
) -> dict:
    """Re-resuelve en cada día con cambio y devuelve qué campos de qué programa cambiaron."""
    checkpoints = sorted({0, *[c.day for c in sc.changes if c.day < days]})
    snaps = {
        d: {k: r.config.model_dump() for k, r in resolve_all(client, markets_at(markets, sc, d)).items()}
        for d in checkpoints
    }
    diffs = []
    for a, b in zip(checkpoints, checkpoints[1:], strict=False):
        for country in snaps[b]:
            for f, v in snaps[b][country].items():
                if snaps[a][country].get(f) != v:
                    diffs.append(
                        {
                            "day": b,
                            "country": country,
                            "field": f,
                            "before": snaps[a][country].get(f),
                            "after": v,
                        }
                    )
    return {"scenario": sc.name, "checkpoints": checkpoints, "diffs": diffs}


def write_scenario_diffs(
    client, markets, days: int, out: Path = PLAYBOOKS / "resolved" / "scenarios"
) -> dict:
    out.mkdir(parents=True, exist_ok=True)
    res = {}
    for name in list_scenarios():
        d = scenario_diff(client, markets, load_scenario(name), days)
        res[name] = d
        (out / f"{name}.json").write_text(json.dumps(d, indent=2, ensure_ascii=False, default=str))
        lines = [
            f"# Escenario `{name}` — diff de configuraciones\n",
            load_scenario(name).description,
            "",
            "| día | país | campo | antes | después |",
            "|---|---|---|---|---|",
        ]
        lines += [
            f"| {x['day']} | {x['country']} | {x['field']} | {x['before']} | {x['after']} |"
            for x in d["diffs"]
        ]
        if not d["diffs"]:
            lines.append("| — | — | sin cambios | | |")
        (out / f"{name}.md").write_text("\n".join(lines) + "\n")
    return res
