"""Receptor de webhooks de prueba: verifica la firma y guarda lo recibido. `make receiver` (puerto 8601)."""

from __future__ import annotations

import hmac
import json
import os

from fastapi import FastAPI, Header, HTTPException, Request

from cardplat.api.webhooks import sign


def create_receiver(secret: str) -> FastAPI:
    app = FastAPI(title="Receptor de webhooks (prueba)")
    app.state.received = []

    @app.post("/hooks")
    async def hooks(request: Request, x_cardplat_signature: str = Header(default="")):
        body = await request.body()
        if not hmac.compare_digest(x_cardplat_signature, sign(secret, body)):
            raise HTTPException(401, "firma inválida")
        app.state.received.append(json.loads(body))
        return {"ok": True}

    @app.get("/received")
    def received():
        return {"n": len(app.state.received), "last": app.state.received[-5:]}

    return app


app = create_receiver(os.environ.get("CARDPLAT_WEBHOOK_SECRET", "dev-webhook-secret"))
