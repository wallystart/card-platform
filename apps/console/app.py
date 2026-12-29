"""Consola de operaciones / call center (E6-S3). `make console`. Solo últimos 4 + token; nunca el PAN."""

from __future__ import annotations

import os

import pandas as pd
import streamlit as st

from cardplat.api.service import VALID_REASONS, OpsService
from cardplat.core.paths import get_paths

paths = get_paths(os.environ.get("CARDPLAT_HOME"))
st.set_page_config(page_title="Consola de operaciones — Card Platform", layout="wide")
st.title("Consola de operaciones")
st.caption("Datos sintéticos · cliente ficticio QuickBite · la tarjeta se muestra solo con últimos 4 y token")

if not (paths.silver / "cards.parquet").exists():
    st.warning("No hay datos procesados. Corré `make run` o `make week`.")
    st.stop()

svc = OpsService(paths)
c1, c2, c3 = st.columns(3)
user_id = c1.text_input("Usuario (user_id)", value=st.query_params.get("user_id", ""))
last4 = c2.text_input("Últimos 4 de la tarjeta")
card_id = c3.text_input("card_id")

if not (user_id or last4 or card_id):
    st.info("Buscá por usuario, últimos 4 o card_id. Ejemplo: U000001")
    st.stop()

cards = svc.search(user_id=user_id or None, last4=last4 or None, card_id=card_id or None)
if not cards:
    st.error("Sin resultados.")
    st.stop()

st.subheader("Tarjetas")
df = pd.DataFrame(cards)[
    [
        "card_id",
        "user_id",
        "program_id",
        "card_type",
        "last4",
        "pan_token",
        "status",
        "block_reason",
        "status_source",
    ]
]
st.dataframe(df, hide_index=True, width="stretch")
sel = st.selectbox("Tarjeta", [c["card_id"] for c in cards])
card = svc.get_card(sel)

left, right = st.columns([2, 1])
with left:
    st.subheader("Transacciones y estado de conciliación")
    tx = svc.transactions(card_id=sel, page_size=100)
    if tx["items"]:
        st.dataframe(pd.DataFrame(tx["items"]), hide_index=True, width="stretch")
        auth = st.selectbox("Ver conciliación de", [t["auth_id"] for t in tx["items"]])
        rec = svc.reconciliation(auth)
        if rec:
            st.write(f"**Estado:** {rec['state']}")
            st.write("Historial: " + " → ".join(f"{h[0]} ({h[1]})" for h in rec["history"]))
            if rec["exceptions"]:
                st.dataframe(pd.DataFrame(rec["exceptions"]), hide_index=True, width="stretch")
    else:
        st.write("Sin transacciones.")
    st.subheader("Excepciones abiertas del usuario")
    ex = svc.user_exceptions(card["user_id"])
    st.dataframe(pd.DataFrame(ex), hide_index=True, width="stretch") if ex else st.write("Ninguna.")

with right:
    st.subheader(f"Tarjeta {card['card_id']} · ****{card['last4'] or ''}")
    st.write(f"Estado: **{card['status']}** ({card['status_source']})")
    with st.form("estado"):
        nuevo = "active" if card["status"] == "blocked" else "blocked"
        st.write(f"Acción: **{'desbloquear' if nuevo == 'active' else 'bloquear'}**")
        motivo = st.selectbox("Motivo (obligatorio)", sorted(VALID_REASONS))
        actor = st.text_input("Operador (obligatorio)")
        if st.form_submit_button("Confirmar"):
            if not actor:
                st.error("El operador es obligatorio: queda en la auditoría.")
            else:
                r = svc.set_card_status(card["card_id"], nuevo, motivo, actor)
                st.success(
                    f"Hecho. Evento {r['event']['event_type']} para el día de negocio {r['business_date']}: "
                    "entra al lake en la próxima corrida."
                )
    st.subheader("Auditoría")
    au = svc.audit(card["card_id"])
    st.dataframe(pd.DataFrame(au), hide_index=True, width="stretch") if au else st.write("Sin acciones.")
