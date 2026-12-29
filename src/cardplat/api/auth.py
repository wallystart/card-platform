"""Auth simple tipo OAuth2 client-credentials: el cliente cambia id+secret por un bearer firmado con HMAC y vencimiento.
Los clientes viven en state/api_clients.json (gitignored); el secreto se guarda hasheado."""

from __future__ import annotations

import base64
import hashlib
import hmac
import json
import secrets
import time
from pathlib import Path

from cardplat.tokenvault.vault import load_key

TTL_S = 3600


def _signing_key() -> bytes:
    return hmac.new(load_key(), b"cardplat-api-tokens", hashlib.sha256).digest()


def _clients_path(state: Path) -> Path:
    return state / "api_clients.json"


def create_client(state: Path, client_id: str, scopes: list[str] | None = None) -> str:
    p = _clients_path(state)
    data = json.loads(p.read_text()) if p.exists() else {}
    secret = secrets.token_urlsafe(24)
    data[client_id] = {
        "secret_sha256": hashlib.sha256(secret.encode()).hexdigest(),
        "scopes": scopes or ["cards:read", "cards:write", "transactions:read", "programs:read"],
    }
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(data, indent=2))
    p.chmod(0o600)
    return secret


def issue_token(state: Path, client_id: str, client_secret: str) -> dict | None:
    p = _clients_path(state)
    data = json.loads(p.read_text()) if p.exists() else {}
    c = data.get(client_id)
    if not c or not hmac.compare_digest(
        c["secret_sha256"], hashlib.sha256(client_secret.encode()).hexdigest()
    ):
        return None
    payload = {"sub": client_id, "scopes": c["scopes"], "exp": int(time.time()) + TTL_S}
    body = base64.urlsafe_b64encode(json.dumps(payload, sort_keys=True).encode()).decode().rstrip("=")
    sig = hmac.new(_signing_key(), body.encode(), hashlib.sha256).hexdigest()
    return {
        "access_token": f"{body}.{sig}",
        "token_type": "Bearer",
        "expires_in": TTL_S,
        "scope": " ".join(c["scopes"]),
    }


def verify_token(token: str) -> dict | None:
    try:
        body, sig = token.rsplit(".", 1)
    except ValueError:
        return None
    if not hmac.compare_digest(sig, hmac.new(_signing_key(), body.encode(), hashlib.sha256).hexdigest()):
        return None
    payload = json.loads(base64.urlsafe_b64decode(body + "=" * (-len(body) % 4)))
    return payload if payload["exp"] > time.time() else None
