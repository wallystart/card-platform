"""Single model gateway (like an AI gateway): EVERY model call goes through here and is recorded in `costs`.

With ANTHROPIC_API_KEY and the `anthropic` package (extra `llm`) it uses Claude; otherwise, the deterministic fallback
that the agent passes (cost 0, model "rules"). Prices to estimate cost: USD per million tokens.
"""

from __future__ import annotations

import os
import time
from collections.abc import Callable

DEFAULT_MODEL = os.environ.get("CARDPLAT_LLM_MODEL", "claude-opus-5-5")
PRICES = {"claude-opus-5-5": (4.0, 20.0), "claude-sonnet-5-5": (2.0, 10.0), "claude-haiku-5-5": (0.10, 0.50)}


def llm_enabled() -> bool:
    if not os.environ.get("ANTHROPIC_API_KEY") or os.environ.get("CARDPLAT_LLM", "on") == "off":
        return False
    try:
        import anthropic  # noqa: F401
    except ImportError:
        return False
    return True


def complete(
    ledger,
    agent: str,
    task_id: str | None,
    purpose: str,
    prompt: str,
    fallback: Callable[[], str],
    system: str = "",
    max_tokens: int = 1024,
) -> dict:
    """Returns {"text", "model", "tokens_in", "tokens_out", "usd", "latency_ms"} and records it in the ledger."""
    t0 = time.perf_counter()
    if llm_enabled():
        import anthropic

        client = anthropic.Anthropic()
        try:
            resp = client.beta.messages.create(
                model=DEFAULT_MODEL,
                max_tokens=max_tokens,
                system=system or anthropic.NOT_GIVEN,
                output_config={"effort": "low"},
                betas=["server-side-fallback-2026-07-01"],
                fallbacks="default",
                messages=[{"role": "user", "content": prompt}],
            )
            if resp.stop_reason == "refusal":
                raise RuntimeError("refusal")
            text = "".join(b.text for b in resp.content if b.type == "text")
            tin, tout = resp.usage.input_tokens, resp.usage.output_tokens
            pin, pout = PRICES.get(resp.model, PRICES[DEFAULT_MODEL])
            out = {
                "text": text,
                "model": resp.model,
                "tokens_in": tin,
                "tokens_out": tout,
                "usd": round(tin / 1e6 * pin + tout / 1e6 * pout, 6),
            }
        except (anthropic.APIError, RuntimeError) as e:
            ledger.event(
                agent, "gateway.error_fallback_reglas", task_id, level="warn", purpose=purpose, error=repr(e)
            )
            out = {"text": fallback(), "model": "rules", "tokens_in": 0, "tokens_out": 0, "usd": 0.0}
    else:
        out = {"text": fallback(), "model": "rules", "tokens_in": 0, "tokens_out": 0, "usd": 0.0}
    out["latency_ms"] = int((time.perf_counter() - t0) * 1000)
    ledger.cost(
        task_id, agent, out["model"], out["tokens_in"], out["tokens_out"], out["usd"], 0.0, out["latency_ms"]
    )
    ledger.event(agent, "gateway.call", task_id, purpose=purpose, model=out["model"], usd=out["usd"])
    return out
