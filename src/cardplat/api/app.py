"""API estilo emisor (E6-S1). Datos sintéticos; cliente ficticio. `make api` → http://127.0.0.1:8600/docs"""

from __future__ import annotations

import os
from typing import Literal

from fastapi import Depends, FastAPI, Form, Header, HTTPException, Query
from pydantic import BaseModel, Field

from cardplat.api.auth import issue_token, verify_token
from cardplat.api.service import OpsService
from cardplat.core.paths import get_paths


class TokenOut(BaseModel):
    access_token: str
    token_type: str
    expires_in: int
    scope: str


class Card(BaseModel):
    card_id: str
    user_id: str
    account_id: str | None = None
    program_id: str | None = None
    card_type: str
    last4: str | None = None
    pan_token: str | None = None
    status: Literal["active", "blocked"]
    block_reason: str | None = None
    issued_date: str | None = None
    status_source: str


class CardCreate(BaseModel):
    user_id: str
    card_type: Literal["virtual", "physical"] = "virtual"


class CardPatch(BaseModel):
    status: Literal["active", "blocked"]
    reason: str = Field(
        min_length=2, description="obligatorio: fraud, lost, user_request, delinquency, other"
    )
    actor: str = Field(min_length=2, description="quién hace el cambio (queda en auditoría)")


class Txn(BaseModel):
    auth_id: str
    card_id: str
    user_id: str
    auth_ts: str
    merchant_id: str
    mcc: str
    txn_amount_minor: int
    txn_currency: str
    billing_amount_minor: int
    billing_currency: str
    installments: int
    status: str
    reconciliation_state: str | None


class TxnPage(BaseModel):
    items: list[Txn]
    page: int
    page_size: int
    total: int
    next_page: int | None


def create_app(home: str | None = None) -> FastAPI:
    paths = get_paths(home or os.environ.get("CARDPLAT_HOME"))
    svc = OpsService(paths)
    app = FastAPI(
        title="Card Platform API (sintética)",
        version="1.0.0",
        description="API de operaciones estilo emisor/procesador. Datos y cliente (QuickBite) ficticios.",
    )

    def principal(authorization: str = Header(default="")) -> dict:
        if not authorization.startswith("Bearer "):
            raise HTTPException(401, "falta bearer token")
        p = verify_token(authorization.removeprefix("Bearer "))
        if not p:
            raise HTTPException(401, "token inválido o vencido")
        return p

    def need(scope: str):
        def dep(p: dict = Depends(principal)) -> dict:
            if scope not in p["scopes"]:
                raise HTTPException(403, f"falta scope {scope}")
            return p

        return dep

    @app.post("/oauth/token", response_model=TokenOut, tags=["auth"])
    def token(grant_type: str = Form(...), client_id: str = Form(...), client_secret: str = Form(...)):
        if grant_type != "client_credentials":
            raise HTTPException(400, "grant_type no soportado")
        t = issue_token(paths.state, client_id, client_secret)
        if not t:
            raise HTTPException(401, "credenciales inválidas")
        return t

    @app.post("/cards", response_model=Card, status_code=201, tags=["cards"])
    def create_card(body: CardCreate, p: dict = Depends(need("cards:write"))):
        try:
            return svc.create_card(body.user_id, body.card_type, actor=p["sub"])
        except KeyError:
            raise HTTPException(404, "usuario inexistente") from None

    @app.get("/cards/{card_id}", response_model=Card, tags=["cards"])
    def get_card(card_id: str, _: dict = Depends(need("cards:read"))):
        c = svc.get_card(card_id)
        if not c:
            raise HTTPException(404, "tarjeta inexistente")
        return c

    @app.patch("/cards/{card_id}", response_model=Card, tags=["cards"])
    def patch_card(card_id: str, body: CardPatch, _: dict = Depends(need("cards:write"))):
        try:
            return svc.set_card_status(card_id, body.status, body.reason, body.actor)["card"]
        except KeyError:
            raise HTTPException(404, "tarjeta inexistente") from None
        except ValueError as e:
            raise HTTPException(422, str(e)) from None

    @app.get("/transactions", response_model=TxnPage, tags=["transactions"])
    def transactions(
        user_id: str | None = None,
        card_id: str | None = None,
        from_: str | None = Query(None, alias="from"),
        to: str | None = None,
        status: str | None = None,
        page: int = Query(1, ge=1),
        page_size: int = Query(50, ge=1, le=200),
        _: dict = Depends(need("transactions:read")),
    ):
        if not (user_id or card_id):
            raise HTTPException(400, "user_id o card_id requerido")
        return svc.transactions(user_id, card_id, from_, to, status, page, page_size)

    @app.get("/transactions/{auth_id}/reconciliation", tags=["transactions"])
    def reconciliation(auth_id: str, _: dict = Depends(need("transactions:read"))):
        r = svc.reconciliation(auth_id)
        if not r:
            raise HTTPException(404, "transacción inexistente")
        return r

    @app.get("/programs/{client}/{country}", tags=["programs"])
    def program(client: str, country: str, _: dict = Depends(need("programs:read"))):
        p = svc.program(client, country)
        if not p:
            raise HTTPException(404, "programa inexistente")
        return p

    @app.get("/health", tags=["ops"])
    def health():
        return {"ok": True, "business_date": svc.business_date()}

    return app


app = create_app() if os.environ.get("CARDPLAT_API_AUTOLOAD", "1") == "1" else None
