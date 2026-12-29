"""Resolvedor: playbook de cliente ∩ playbook de mercado → ProgramConfig propuesto + conflictos.

Regla de negocio: el resolvedor PROPONE una configuración remediada (siempre válida contra las reglas del mercado);
los conflictos `block` quedan pendientes de aprobación humana (status=blocked). Nunca se auto-aprueban.
Las fórmulas de métricas de costo son SINTÉTICAS (factor impositivo inventado por mercado).
"""

from __future__ import annotations

import json
import math
from dataclasses import asdict, dataclass, field
from pathlib import Path
from typing import Literal

import yaml
from pydantic import BaseModel

from cardplat.playbooks.models import PLAYBOOKS, ClientPlaybook, MarketPlaybook

Severity = Literal["block", "warn"]

# Factor impositivo y puntos fijos SINTÉTICOS por métrica local de costo.
METRIC_ADJ = {"CFT": (1.21, 0.0), "CAT": (1.16, 0.0), "CET": (1.0, 3.38), "EA": (1.0, 0.0), "APR": (1.0, 0.0)}
HIGH_INFLATION_MONTHLY_PCT = 2.0


def effective_annual_pct(apr_pct: float) -> float:
    return ((1 + apr_pct / 1200) ** 12 - 1) * 100


def disclosed_rate_pct(apr_pct: float, metric: str) -> float:
    if metric == "APR":
        return apr_pct
    factor, pp = METRIC_ADJ[metric]
    return effective_annual_pct(apr_pct * factor) + pp


def max_apr_for_cap(cap_pct: float, metric: str) -> float:
    """APR máximo cuyo costo divulgado no supera el tope (búsqueda binaria; monótona)."""
    lo, hi = 0.0, 500.0
    for _ in range(80):
        mid = (lo + hi) / 2
        if (
            disclosed_rate_pct(mid, metric) <= cap_pct - 1e-4
        ):  # margen: el valor se publica redondeado a 4 dec
            lo = mid
        else:
            hi = mid
    return math.floor(lo * 1e4) / 1e4


@dataclass
class Conflict:
    code: str
    severity: Severity
    message: str
    remediation: str


class ProgramConfig(BaseModel):
    program_id: str
    client: str
    country: str
    market: str  # mercado cuyas reglas aplican (GLOBAL si no hay emisión local)
    product: str
    billing_currency: str
    settlement_rail: Literal["local_fiat", "usd", "usdc"]
    cost_disclosure_metric: str
    apr_pct: float
    disclosed_rate_pct: float
    max_rate_cap_pct: float | None
    initial_line_minor: int
    line_currency: str
    line_indexation_monthly_pct: float | None
    min_score: int
    grace_days: int
    installments_enabled: bool
    installments_max: int
    installments_interest_free_max: int
    statement_cycle_days: int
    days_to_block: int
    kyc_level: int
    status: Literal["ok", "ok_with_warnings", "blocked"]
    conflicts: list[str]
    synthetic: bool = True


@dataclass
class Resolution:
    config: ProgramConfig
    conflicts: list[Conflict] = field(default_factory=list)

    @property
    def blocked(self) -> bool:
        return any(c.severity == "block" for c in self.conflicts)


def resolve(
    client: ClientPlaybook, market: MarketPlaybook, markets: dict[str, MarketPlaybook] | None = None
) -> Resolution:
    conflicts: list[Conflict] = []
    country = market.country
    rules = market
    if not market.local_issuing:
        if not markets or "GLOBAL" not in markets:
            raise ValueError("mercado sin emisión local y no hay playbook GLOBAL")
        rules = markets["GLOBAL"]
        conflicts.append(
            Conflict(
                "NO_LOCAL_ISSUING_USE_GLOBAL",
                "warn",
                f"{country} no tiene emisión local: el programa corre sobre Global Card ({rules.currency}, "
                f"liquidación {rules.settlement}).",
                "Emitir Global Card en USD; el usuario ve el consumo en su moneda con FX del día.",
            )
        )

    billing_ccy = rules.currency
    fx = rules.fx_regime
    # 1) Pricing en moneda extranjera en mercado con control cambiario
    if client.pricing_currency != rules.currency and fx.type == "controlled":
        conflicts.append(
            Conflict(
                "FX_PRICING_IN_CONTROLLED_MARKET",
                "block",
                f"QuickBite quiere precios en {client.pricing_currency} pero {country} tiene control cambiario: "
                f"el usuario pagaría con recargo de {fx.foreign_purchase_surcharge_pct}% y brecha de "
                f"{fx.parallel_spread_pct}%.",
                f"Fijar precios y línea en {rules.currency} al tipo oficial.",
            )
        )

    # 2) Métrica de costo
    metric = rules.cost_disclosure_metric
    apr = client.apr_pct
    if metric != client.pricing_model:
        conflicts.append(
            Conflict(
                "COST_METRIC_MISMATCH",
                "warn",
                f"El cliente comunica {client.pricing_model} {apr:.1f}%; {country} exige informar {metric} "
                f"(≈ {disclosed_rate_pct(apr, metric):.1f}% con supuestos sintéticos).",
                f"Mostrar {metric} en el resumen y en la oferta; APR solo como dato secundario.",
            )
        )

    # 3) Tope de tasa
    cap = rules.max_rate_cap_pct
    if cap is not None and round(disclosed_rate_pct(apr, metric), 4) > cap:  # se compara lo que se publica
        new_apr = max_apr_for_cap(cap, metric)
        conflicts.append(
            Conflict(
                "RATE_ABOVE_CAP",
                "block",
                f"{metric} {disclosed_rate_pct(apr, metric):.1f}% supera el tope de {cap:.1f}% de {country}.",
                f"Bajar APR a {new_apr:.2f}% (→ {metric} {disclosed_rate_pct(new_apr, metric):.1f}%).",
            )
        )
        apr = new_apr

    # 4) Cuotas
    inst = rules.installments
    inst_enabled = client.installments_offer.enabled and inst.allowed
    inst_max = min(client.installments_offer.max, inst.max) if inst_enabled else 1
    interest_free_max = inst_max if client.installments_offer.interest_free else 0
    if inst_enabled and inst.interest_free_common and not client.installments_offer.interest_free:
        conflicts.append(
            Conflict(
                "INSTALLMENTS_EXPECTED_INTEREST_FREE",
                "warn",
                f"En {country} los usuarios esperan cuotas sin interés; QuickBite las ofrece con interés.",
                "Ofrecer hasta 3 cuotas sin interés financiadas por el comercio (QuickBite) en su propia app.",
            )
        )
        interest_free_max = min(3, inst_max)

    # 5) KYC
    kyc = client.kyc_level
    if client.kyc_level < rules.kyc_level_required:
        conflicts.append(
            Conflict(
                "KYC_BELOW_MARKET",
                "block",
                f"KYC nivel {client.kyc_level} del cliente es menor al nivel {rules.kyc_level_required} que exige "
                f"{country}.",
                f"Subir el onboarding a KYC nivel {rules.kyc_level_required} (documento + prueba de vida).",
            )
        )
        kyc = rules.kyc_level_required

    # 6) Línea de crédito en moneda local y erosión por inflación
    line_ccy = client.credit_policy.initial_line.currency
    line_minor = client.credit_policy.initial_line.amount_minor
    if line_ccy != billing_ccy:
        if line_ccy != "USD":
            raise ValueError("solo se soportan líneas en USD o en moneda local")
        line_minor = int(round(line_minor * fx.usd_rate))
        line_ccy = billing_ccy
    indexation = None
    infl = market.inflation_monthly_pct
    if infl >= HIGH_INFLATION_MONTHLY_PCT and not client.credit_policy.line_indexation:
        conflicts.append(
            Conflict(
                "CREDIT_LINE_EROSION_BY_INFLATION",
                "warn",
                f"Con inflación mensual de {infl}% una línea nominal fija pierde ~{(1 - (1 + infl / 100) ** -6) * 100:.0f}% "
                f"de poder de compra en 6 meses.",
                f"Indexar la línea mensualmente por inflación ({infl}% sintético).",
            )
        )
        indexation = infl

    status = (
        "blocked"
        if any(c.severity == "block" for c in conflicts)
        else ("ok_with_warnings" if conflicts else "ok")
    )
    cfg = ProgramConfig(
        program_id=f"{client.client[:2].upper()}-{country}",
        client=client.client,
        country=country,
        market=rules.country,
        product=client.product,
        billing_currency=billing_ccy,
        settlement_rail=rules.settlement,
        cost_disclosure_metric=metric,
        apr_pct=round(apr, 4),
        disclosed_rate_pct=round(disclosed_rate_pct(apr, metric), 4),
        max_rate_cap_pct=cap,
        initial_line_minor=line_minor,
        line_currency=line_ccy,
        line_indexation_monthly_pct=indexation,
        min_score=client.credit_policy.min_score,
        grace_days=client.credit_policy.grace_days,
        installments_enabled=inst_enabled,
        installments_max=inst_max,
        installments_interest_free_max=interest_free_max,
        statement_cycle_days=client.statement_cycle_days,
        days_to_block=client.collections.days_to_block,
        kyc_level=kyc,
        status=status,
        conflicts=[c.code for c in conflicts],
    )
    return Resolution(cfg, conflicts)


def resolve_all(client: ClientPlaybook, markets: dict[str, MarketPlaybook]) -> dict[str, Resolution]:
    return {c: resolve(client, markets[c], markets) for c in client.target_countries}


def write_resolutions(res: dict[str, Resolution], out: Path = PLAYBOOKS / "resolved") -> dict:
    out.mkdir(parents=True, exist_ok=True)
    allc = {}
    for country, r in res.items():
        p = out / f"{r.config.client}_{country}.yaml"
        p.write_text(
            "# GENERADO por cardplat.playbooks.resolver — no editar a mano. Valores sintéticos.\n"
            + yaml.safe_dump(r.config.model_dump(), sort_keys=False, allow_unicode=True)
        )
        allc[f"{r.config.client}_{country}"] = [asdict(c) for c in r.conflicts]
    (out / "conflicts.json").write_text(json.dumps(allc, indent=2, ensure_ascii=False))
    return allc


def load_resolved(out: Path = PLAYBOOKS / "resolved") -> dict[str, ProgramConfig]:
    return {
        c.country: c
        for c in (
            ProgramConfig.model_validate(yaml.safe_load(p.read_text())) for p in sorted(out.glob("*_*.yaml"))
        )
    }
