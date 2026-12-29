"""Esquemas de playbooks. TODOS los valores de mercado son SINTÉTICOS: no representan la regulación real."""

from __future__ import annotations

from pathlib import Path
from typing import Literal

import yaml
from pydantic import BaseModel, ConfigDict, Field, ValidationError, model_validator

from cardplat.core.paths import REPO

PLAYBOOKS = REPO / "playbooks"


class Strict(BaseModel):
    model_config = ConfigDict(extra="forbid")


class FxRegime(Strict):
    type: Literal["free", "controlled"]
    usd_rate: float = Field(gt=0, description="unidades de moneda local por USD (oficial si controlled)")
    official_rate: float | None = Field(default=None, gt=0)
    parallel_spread_pct: float | None = Field(default=None, ge=0)
    foreign_purchase_surcharge_pct: float | None = Field(default=None, ge=0)

    @model_validator(mode="after")
    def _controlled_needs_fields(self):
        if self.type == "controlled":
            missing = [
                f
                for f in ("official_rate", "parallel_spread_pct", "foreign_purchase_surcharge_pct")
                if getattr(self, f) is None
            ]
            if missing:
                raise ValueError(f"fx_regime controlled requiere {missing}")
        return self


class Installments(Strict):
    allowed: bool
    interest_free_common: bool = False
    max: int = Field(ge=1, le=48, default=1)


class MarketPlaybook(Strict):
    country: str = Field(pattern=r"^[A-Z]{2}$|^GLOBAL$")
    currency: str = Field(pattern=r"^[A-Z]{3}$")
    local_issuing: bool
    fx_regime: FxRegime
    inflation_monthly_pct: float = Field(ge=0, le=100)
    installments: Installments
    cost_disclosure_metric: Literal["CFT", "CAT", "APR", "EA", "CET"]
    max_rate_cap_pct: float | None = Field(default=None, gt=0)
    data_residency: Literal["local", "any"]
    settlement: Literal["local_fiat", "usd", "usdc"]
    kyc_level_required: int = Field(ge=1, le=3)
    synthetic: Literal[True] = True


class Money(Strict):
    amount_minor: int = Field(ge=0)
    currency: str = Field(pattern=r"^[A-Z]{3}$")


class CreditPolicy(Strict):
    min_score: int = Field(ge=300, le=850)
    initial_line: Money
    line_growth_pct_per_cycle: float = Field(ge=0, le=100)
    grace_days: int = Field(ge=0, le=60)
    line_indexation: bool = False


class InstallmentsOffer(Strict):
    enabled: bool
    max: int = Field(ge=1, le=48)
    interest_free: bool = False


class Collections(Strict):
    days_to_block: int = Field(ge=1, le=180)


class ClientPlaybook(Strict):
    client: str
    product: Literal["virtual_credit_card", "physical_credit_card", "prepaid_card"]
    pricing_currency: str = Field(pattern=r"^[A-Z]{3}$")
    pricing_model: Literal["APR"]
    apr_pct: float = Field(gt=0, le=500)
    credit_policy: CreditPolicy
    installments_offer: InstallmentsOffer
    statement_cycle_days: int = Field(ge=7, le=45)
    collections: Collections
    target_countries: list[str]
    kyc_level: int = Field(ge=1, le=3)


class PlaybookError(ValueError):
    pass


def _load(path: Path, model):
    data = yaml.safe_load(Path(path).read_text())
    try:
        return model.model_validate(data)
    except ValidationError as e:
        errs = "; ".join(f"{'.'.join(map(str, x['loc'])) or '<raíz>'}: {x['msg']}" for x in e.errors())
        raise PlaybookError(f"{Path(path).name} inválido → {errs}") from None


def load_market(path: Path) -> MarketPlaybook:
    return _load(path, MarketPlaybook)


def load_client(path: Path) -> ClientPlaybook:
    return _load(path, ClientPlaybook)


def load_markets(root: Path = PLAYBOOKS) -> dict[str, MarketPlaybook]:
    return {m.country: m for m in (load_market(p) for p in sorted((root / "markets").glob("*.yaml")))}


def load_clients(root: Path = PLAYBOOKS) -> dict[str, ClientPlaybook]:
    return {c.client: c for c in (load_client(p) for p in sorted((root / "clients").glob("*.yaml")))}
