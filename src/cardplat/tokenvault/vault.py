"""Token vault: PAN → stable token (HMAC-SHA256). It lives in state/vault.db, separate from the lake.

The key comes from $CARDPLAT_VAULT_KEY or ~/.config/cardplat/vault.key (created if missing). Never in the repo.
The vault stores the token, BIN, last 4 and card_id; it does NOT store the PAN (this exercise needs no
detokenization).
"""

from __future__ import annotations

import hashlib
import hmac
import os
import secrets
import sqlite3
from pathlib import Path

KEY_FILE = Path.home() / ".config" / "cardplat" / "vault.key"


def load_key() -> bytes:
    env = os.environ.get("CARDPLAT_VAULT_KEY")
    if env:
        return env.encode()
    if not KEY_FILE.exists():
        KEY_FILE.parent.mkdir(parents=True, exist_ok=True)
        KEY_FILE.write_text(secrets.token_hex(32))
        KEY_FILE.chmod(0o600)
    return KEY_FILE.read_text().strip().encode()


class TokenVault:
    def __init__(self, db_path: Path, key: bytes | None = None):
        self.key = key or load_key()
        db_path.parent.mkdir(parents=True, exist_ok=True)
        self.db = sqlite3.connect(db_path)
        self.db.execute("""create table if not exists tokens (
            pan_token text primary key, bin text not null, last4 text not null, card_id text)""")

    def token(self, pan: str) -> str:
        return "tok_" + hmac.new(self.key, pan.encode(), hashlib.sha256).hexdigest()[:32]

    def tokenize(self, pan: str, card_id: str | None = None) -> dict:
        t = {"pan_token": self.token(pan), "bin": pan[:6], "last4": pan[-4:]}
        self.db.execute(
            "insert into tokens(pan_token, bin, last4, card_id) values (?,?,?,?) "
            "on conflict(pan_token) do update set card_id=coalesce(excluded.card_id, card_id)",
            (t["pan_token"], t["bin"], t["last4"], card_id),
        )
        return t

    def card_for(self, token: str) -> str | None:
        r = self.db.execute("select card_id from tokens where pan_token=?", (token,)).fetchone()
        return r[0] if r else None

    def close(self) -> None:
        self.db.commit()
        self.db.close()


def mask_pan(pan: str) -> str:
    return pan[:6] + "*" * (len(pan) - 10) + pan[-4:] if len(pan) >= 13 else "****"
