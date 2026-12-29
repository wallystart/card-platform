"""Datos del tablero de agentes y del panel de ROI (E11-S1/S2). Todo sale de logs: ledger + recon. Sin "horas ahorradas"."""

from __future__ import annotations

import json
import sqlite3
from datetime import UTC, datetime, timedelta
from pathlib import Path

import duckdb

from cardplat.agents.ledger import Ledger
from cardplat.agents.runtime import live_state, load_cards
from cardplat.core.paths import Paths


def _rows(con: sqlite3.Connection, sql: str, args=()) -> list[dict]:
    con.row_factory = sqlite3.Row
    return [dict(r) for r in con.execute(sql, args).fetchall()]


def agent_cards(paths: Paths, now: datetime | None = None) -> list[dict]:
    now = now or datetime.now(UTC)
    led = Ledger(paths.state / "agents.db")
    names = [r["name"] for r in _rows(led.db, "select name from agents order by name")]
    cards = {c["name"]: c for c in load_cards().values()}
    day0 = (now - timedelta(days=1)).isoformat()
    week0 = (now - timedelta(days=7)).isoformat()
    out = []
    for n in names:
        st = live_state(led, n, now)
        done = _rows(
            led.db,
            "select count(*) filter (where finished_at >= ?) hoy, count(*) filter (where finished_at >= ?)"
            " semana, count(*) total from tasks where agent=? and status='done'",
            (day0, week0, n),
        )[0]
        cost = _rows(
            led.db,
            "select coalesce(sum(usd),0) usd, coalesce(sum(compute_s),0) compute_s, "
            "coalesce(sum(tokens_in+tokens_out),0) tokens from costs where agent=?",
            (n,),
        )[0]
        last = _rows(
            led.db,
            "select kind, status, finished_at from tasks where agent=? order by created_at desc limit 1",
            (n,),
        )
        origin = json.loads(_rows(led.db, "select card from agents where name=?", (n,))[0]["card"]).get(
            "origin", "operacion"
        )
        out.append(
            {
                **st,
                "role": cards.get(n, {}).get("role", ""),
                "description": cards.get(n, {}).get("description", ""),
                "done_today": done["hoy"],
                "done_week": done["semana"],
                "done_total": done["total"],
                "usd": round(cost["usd"], 4),
                "compute_s": round(cost["compute_s"], 1),
                "tokens": cost["tokens"],
                "last_task": last[0] if last else None,
                "origin": origin,
            }
        )
    led.close()
    return out


def verifier_first_pass_rate(paths: Paths) -> dict:
    led = Ledger(paths.state / "agents.db")
    rows = _rows(led.db, "select day, attempt, verdict from verifications order by ts")
    led.close()
    days = {}
    for r in rows:
        if r["attempt"] == 1:
            days.setdefault(r["day"], r["verdict"])
    n = len(days)
    return {
        "days": n,
        "first_pass": sum(v == "PASS" for v in days.values()),
        "rate": round(sum(v == "PASS" for v in days.values()) / n, 3) if n else None,
    }


def timeline(paths: Paths, limit: int = 400) -> list[dict]:
    led = Ledger(paths.state / "agents.db")
    rows = _rows(
        led.db,
        "select task_id, agent, kind, status, started_at, finished_at, story, origin, attempt from tasks "
        "where started_at is not null order by started_at desc limit ?",
        (limit,),
    )
    led.close()
    return rows[::-1]


def pending_human(paths: Paths) -> list[dict]:
    led = Ledger(paths.state / "agents.db")
    rows = _rows(
        led.db,
        "select proposal_id, kind, ref, agent, amount_usd_minor, summary, created_at from proposals "
        "where status='pendiente_humano' order by amount_usd_minor desc, created_at",
    )
    led.close()
    return rows


# ---------------------------------------------------------------------- E11-S2 ROI medido por logs
def roi(paths: Paths) -> dict:
    led = Ledger(paths.state / "agents.db")
    db = led.db
    per_day = _rows(
        db,
        "select substr(finished_at,1,10) dia, count(*) n from tasks where status='done' "
        "group by 1 order by 1",
    )
    by_run_day = _rows(
        db,
        "select json_extract(payload,'$.day') dia_negocio, count(*) n from tasks "
        "where status in ('done','pendiente_humano') and json_extract(payload,'$.day') is not null "
        "group by 1 order by 1",
    )
    rework = _rows(db, "select count(*) n from tasks where attempt > 1")[0]["n"]
    total_tasks = _rows(db, "select count(*) n from tasks")[0]["n"]
    cost = _rows(db, "select coalesce(sum(usd),0) usd, coalesce(sum(compute_s),0) cs from costs")[0]
    llm_calls = _rows(
        db,
        "select model, count(*) n, coalesce(sum(usd),0) usd from costs where model <> 'compute' group by 1",
    )
    decided = _rows(db, "select created_at, decided_at from proposals where decided_at is not null")
    lead_prop_h = [
        (datetime.fromisoformat(r["decided_at"]) - datetime.fromisoformat(r["created_at"])).total_seconds()
        / 3600
        for r in decided
    ]
    vrows = _rows(db, "select day, attempt, verdict, checks from verifications order by day, attempt")
    led.close()
    exc_p = paths.lake / "recon" / "recon_exceptions.parquet"
    aging, lead_exc, resolved_n = [], None, 0
    if exc_p.exists():
        aging = [
            dict(zip(("tramo", "n", "usd"), r, strict=True))
            for r in duckdb.sql(f"""
            select case when age_days <= 1 then '0-1 d' when age_days <= 3 then '2-3 d' when age_days <= 7 then '4-7 d'
                   else '8+ d' end tramo, count(*), round(sum(amount_at_risk_usd_minor)/100.0, 2)
            from read_parquet('{exc_p}') where status='open' group by 1 order by 1""").fetchall()
        ]
        resolved_n = duckdb.sql(
            f"select count(*) from read_parquet('{exc_p}') where resolution='RESOLVED_LATE_ARRIVAL'"
        ).fetchall()[0][0]
        # desde que se abrió MISSING (auth + 4 d) hasta que llegó la presentación tardía
        lags = duckdb.sql(f"""select avg(cast(json_extract_string(evidence,'$.lag_dias') as int) - 4)
                              from read_parquet('{exc_p}') where resolution='RESOLVED_LATE_ARRIVAL'""").fetchall()[
            0
        ][0]
        lead_exc = round(lags, 2) if lags is not None else None
    usd = cost["usd"]
    n_done = sum(d["n"] for d in per_day)
    return {
        "tareas_por_dia": per_day,
        "tareas_por_dia_negocio": by_run_day,
        "retrabajo": {
            "tareas_reintentadas": rework,
            "total": total_tasks,
            "tasa": round(rework / total_tasks, 3) if total_tasks else 0,
        },
        "costo": {
            "usd_total": round(usd, 4),
            "compute_s_total": round(cost["cs"], 1),
            "usd_por_tarea": round(usd / n_done, 5) if n_done else 0,
            "usd_por_excepcion_resuelta": round(usd / resolved_n, 5) if resolved_n else None,
            "llamadas_modelo": llm_calls,
        },
        "lead_time": {
            "excepcion_a_resolucion_dias_promedio": lead_exc,
            "resueltas": resolved_n,
            "propuesta_a_decision_h": round(sum(lead_prop_h) / len(lead_prop_h), 2) if lead_prop_h else None,
        },
        "excepciones_abiertas_por_antiguedad": aging,
        "verificador": vrows,
        "primer_intento": verifier_first_pass_rate(paths),
    }


def before_after(paths: Paths) -> list[dict]:
    """Misma data: qué entrega la corrida 'solo reglas' (pipeline determinista) vs 'con agentes'. Solo conteos de logs."""
    exc_p = paths.lake / "recon" / "recon_exceptions.parquet"
    n_exc = (
        duckdb.sql(f"select count(*) from read_parquet('{exc_p}')").fetchall()[0][0] if exc_p.exists() else 0
    )
    n_money = (
        duckdb.sql(
            f"select count(*) from read_parquet('{exc_p}') where proposal_status='pendiente_humano'"
        ).fetchall()[0][0]
        if exc_p.exists()
        else 0
    )
    led = Ledger(paths.state / "agents.db")
    q = lambda sql: led.db.execute(sql).fetchone()[0]  # noqa: E731
    props = q("select count(*) from proposals where kind='ajuste'")
    prog = q("select count(*) from proposals where kind='programa'")
    contr = q("select count(*) from proposals where kind='contrato'")
    summaries = q("select count(*) from tasks where kind='summary' and status='done'")
    verifs = q("select count(*) from verifications")
    fails_caught = q("select count(*) from verifications where verdict='FAIL'")
    escal = q("select count(*) from proposals where kind='escalamiento'")
    usd = q("select coalesce(sum(usd),0) from costs")
    led.close()
    days = len(list((paths.runs / "days").glob("*"))) if (paths.runs / "days").exists() else 0
    return [
        {
            "métrica": "Excepciones detectadas",
            "solo_reglas": n_exc,
            "con_agentes": n_exc,
            "nota": "la detección es determinista en ambos casos",
        },
        {
            "métrica": "Excepciones de plata con propuesta redactada y priorizada",
            "solo_reglas": 0,
            "con_agentes": min(props, n_money),
            "nota": "Balanza: propuesta en pendiente_humano por monto en riesgo",
        },
        {
            "métrica": "Programas con conflicto explicado para aprobar",
            "solo_reglas": 0,
            "con_agentes": prog,
            "nota": "Aduana",
        },
        {
            "métrica": "Drift con propuesta de corrección",
            "solo_reglas": 0,
            "con_agentes": contr,
            "nota": "Lupa",
        },
        {
            "métrica": "Resúmenes diarios con SQL por número",
            "solo_reglas": 0,
            "con_agentes": summaries,
            "nota": f"Brújula, {days} días",
        },
        {"métrica": "Verificaciones independientes", "solo_reglas": 0, "con_agentes": verifs, "nota": "Juez"},
        {
            "métrica": "Fallas del Juez re-planificadas / escaladas",
            "solo_reglas": 0,
            "con_agentes": f"{fails_caught} / {escal}",
            "nota": "Atlas",
        },
        {
            "métrica": "Costo de modelo (USD)",
            "solo_reglas": 0.0,
            "con_agentes": round(usd, 4),
            "nota": "0 si corre sin API key (modo reglas)",
        },
    ]


def ledger_exists(paths: Paths) -> bool:
    return Path(paths.state / "agents.db").exists()
