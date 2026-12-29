"""Tablero de agentes + ROI (E11-S1/S2) y de negocio (E11-S3). `make board`. Datos sintéticos."""

from __future__ import annotations

import os
from datetime import UTC, datetime

import pandas as pd
import streamlit as st

from cardplat.agents import board_data as B
from cardplat.agents.ledger import Ledger
from cardplat.core.paths import get_paths

paths = get_paths(os.environ.get("CARDPLAT_HOME"))
st.set_page_config(page_title="Equipo de agentes — Card Platform", layout="wide")
st.caption("Proyecto de práctica · datos y parámetros de mercado SINTÉTICOS · cliente ficticio QuickBite")

if not B.ledger_exists(paths):
    st.warning("No hay ledger todavía. Corré `make week` (o `make demo`).")
    st.stop()

ICON = {"trabajando": "🟢", "ocioso": "⚪", "dormido": "🌙", "bloqueado": "🟠", "caído": "🔴"}
tab_ag, tab_roi, tab_biz = st.tabs(["Agentes", "ROI medido por logs", "Negocio"])

with tab_ag:
    now = datetime.now(UTC)
    cards = B.agent_cards(paths, now)
    fp = B.verifier_first_pass_rate(paths)
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Agentes registrados", len(cards))
    c2.metric("Tareas completadas (total)", sum(c["done_total"] for c in cards))
    c3.metric("PASS del Juez al primer intento", f"{fp['first_pass']}/{fp['days']}" if fp["days"] else "—")
    c4.metric("Costo acumulado (USD)", f"{sum(c['usd'] for c in cards):.4f}")
    cols = st.columns(4)
    for i, c in enumerate(cards):
        with cols[i % 4].container(border=True):
            st.markdown(f"### {ICON.get(c['state'], '')} {c['agent']}")
            st.caption(f"{c['role']} · {c['origin']}")
            st.write(f"**Estado:** {c['state']}" + (f" — {c['task']}" if c["task"] else ""))
            st.write(
                f"Hoy: **{c['done_today']}** · semana: **{c['done_week']}** · total: **{c['done_total']}**"
            )
            st.write(f"Costo: USD {c['usd']:.4f} · cómputo {c['compute_s']} s · tokens {c['tokens']}")
            if c["next_run_at"]:
                st.caption(f"Próxima corrida: {c['next_run_at'][:16]}")
    st.subheader("Timeline de tareas")
    tl = pd.DataFrame(B.timeline(paths))
    if not tl.empty:
        import altair as alt

        tl["inicio"] = pd.to_datetime(tl["started_at"])
        tl["fin"] = pd.to_datetime(tl["finished_at"].fillna(tl["started_at"]))
        tl["fin"] = tl[["inicio", "fin"]].max(axis=1) + pd.Timedelta(milliseconds=300)
        chart = (
            alt.Chart(tl)
            .mark_bar()
            .encode(
                x="inicio:T",
                x2="fin:T",
                y=alt.Y("agent:N", title=None),
                color=alt.Color(
                    "status:N",
                    scale=alt.Scale(
                        domain=["done", "pendiente_humano", "failed", "running", "blocked"],
                        range=["#2e7d32", "#ef6c00", "#c62828", "#1565c0", "#6d4c41"],
                    ),
                ),
                tooltip=["agent", "kind", "status", "story", "attempt", "started_at", "finished_at"],
            )
            .properties(height=320)
        )
        st.altair_chart(chart, width="stretch")
    st.subheader("Cola de pendiente_humano")
    pend = pd.DataFrame(B.pending_human(paths))
    if pend.empty:
        st.success("Nada esperando decisión humana.")
    else:
        pend["usd"] = pend["amount_usd_minor"] / 100
        st.dataframe(
            pend[["proposal_id", "kind", "agent", "usd", "summary", "created_at"]],
            width="stretch",
            hide_index=True,
        )
        with st.form("decidir"):
            st.write("Decidir una propuesta (solo humanos; los agentes no pueden aprobar plata).")
            pid = st.selectbox("Propuesta", pend["proposal_id"].tolist())
            quien = st.text_input("Tu nombre")
            ok, no = st.columns(2)
            ap = ok.form_submit_button("Aprobar")
            rj = no.form_submit_button("Rechazar")
            if (ap or rj) and quien:
                try:
                    led = Ledger(paths.state / "agents.db")
                    led.decide(pid, quien, approve=bool(ap))
                    led.close()
                    st.success(f"{pid} → {'aprobada' if ap else 'rechazada'} por {quien}")
                except PermissionError as e:
                    st.error(str(e))

with tab_roi:
    r = B.roi(paths)
    st.caption("Solo métricas que salen de logs del sistema. Nada de 'horas ahorradas'.")
    a, b, c, d = st.columns(4)
    a.metric(
        "Retrabajo (tareas reintentadas)",
        f"{r['retrabajo']['tareas_reintentadas']}/{r['retrabajo']['total']}",
    )
    b.metric("Costo por tarea (USD)", r["costo"]["usd_por_tarea"])
    c.metric("Excepción → resolución (días, tardías)", r["lead_time"]["excepcion_a_resolucion_dias_promedio"])
    d.metric("PASS al primer intento", r["primer_intento"]["rate"])
    st.subheader("Tareas completadas por día de negocio")
    if r["tareas_por_dia_negocio"]:
        st.bar_chart(pd.DataFrame(r["tareas_por_dia_negocio"]).set_index("dia_negocio"))
    st.subheader("Excepciones abiertas por antigüedad y monto en riesgo")
    st.dataframe(pd.DataFrame(r["excepciones_abiertas_por_antiguedad"]), hide_index=True)
    st.subheader("Antes / después sobre los mismos datos")
    st.dataframe(pd.DataFrame(B.before_after(paths)).astype(str), hide_index=True, width="stretch")
    st.subheader("Verificaciones del Juez por día")
    st.dataframe(pd.DataFrame(r["verificador"]), hide_index=True, width="stretch")
    st.subheader("Llamadas al gateway de modelos")
    st.dataframe(pd.DataFrame(r["costo"]["llamadas_modelo"]), hide_index=True)

with tab_biz:
    try:
        from cardplat.metrics.business import render_business

        render_business(st, paths)
    except ImportError:
        st.info("El tablero de negocio llega con E11-S3.")
