"""Business dashboard (E11-S3): KPIs per program with SQL and confidence, AR nominal vs real, daily reconciliation and
scenario impact (FX controls on/off, devaluation, inflation). SYNTHETIC values."""

from __future__ import annotations

import json

import duckdb

from cardplat.core.paths import REPO, Paths
from cardplat.metrics.confidence import confidence, metric_values

KPI_SQL = "select * from read_parquet('{gold}/fct_program_kpis.parquet') order by program_id"


def _df(sql: str):
    return duckdb.sql(sql).df()


def business_data(paths: Paths) -> dict:
    from cardplat.playbooks.models import load_markets
    from cardplat.playbooks.scenarios import fx_and_inflation, list_scenarios, load_scenario

    G = paths.gold
    kpis = _df(KPI_SQL.format(gold=G))
    ar = _df(
        f"select * from read_parquet('{G}/rpt_ar_nominal_vs_real.parquet') where periodo_tipo='dia' order by 2"
    )
    recon = _df(
        f"select date, state, sum(transactions) n from read_parquet('{G}/fct_recon_daily.parquet') "
        "group by 1, 2 order by 1, 2"
    )
    markets = load_markets()
    scen = {}
    for name in list_scenarios():
        fx, infl = fx_and_inflation(markets, load_scenario(name), "2026-12-01", 7, 42)
        diffs = (
            json.loads((REPO / "playbooks/resolved/scenarios" / f"{name}.json").read_text())["diffs"]
            if (REPO / "playbooks/resolved/scenarios" / f"{name}.json").exists()
            else []
        )
        scen[name] = {
            "ar_fx": [
                (r["date"], r["official_rate"], r["parallel_rate"]) for r in fx if r["country"] == "AR"
            ],
            "ar_infl": [(r["date"], r["monthly_pct"]) for r in infl if r["country"] == "AR"],
            "diffs": diffs,
        }
    return {
        "kpis": kpis,
        "kpi_sql": KPI_SQL,
        "metrics": metric_values(paths),
        "confidence": confidence(paths),
        "ar": ar,
        "recon": recon,
        "scenarios": scen,
    }


def render_business(st, paths: Paths) -> None:
    import pandas as pd

    d = business_data(paths)
    st.caption(
        "Parámetros de mercado SINTÉTICOS (no son la regulación real). Cada número trae su SQL y su confianza."
    )
    c = d["confidence"]
    st.metric(
        "Confianza global (calidad × conciliación)",
        f"{c['confidence']:.3f}",
        help=f"tests {c['quality_pass_rate']:.4f} × conciliado {c['reconciled_rate']:.4f}",
    )
    cols = st.columns(4)
    for i, m in enumerate(d["metrics"]):
        v = m["value"]
        txt = (
            f"{v:,.4f}"
            if isinstance(v, float) and v < 10
            else (f"{v:,.2f}" if isinstance(v, float) else f"{v:,}")
        )
        with cols[i % 4].container(border=True):
            st.metric(m["label"], txt, help=m["definition"])
            st.caption(f"confianza {m['confidence']:.3f} · owner {m['owner']}")
            with st.expander("SQL"):
                st.code(m["sql"], language="sql")
    st.subheader("KPIs por programa y país")
    st.dataframe(d["kpis"], hide_index=True, width="stretch")
    with st.expander("SQL de la tabla"):
        st.code(d["kpi_sql"], language="sql")
    st.subheader("Argentina: gasto nominal vs real vs USD")
    if not d["ar"].empty:
        ar = d["ar"].set_index("periodo")[["nominal_ars_minor", "real_ars_minor"]] / 100
        st.line_chart(ar)
    st.subheader("Estado de conciliación diario")
    if not d["recon"].empty:
        st.bar_chart(d["recon"].pivot_table(index="date", columns="state", values="n", fill_value=0))
    st.subheader("Impacto de escenarios")
    name = st.selectbox("Escenario", list(d["scenarios"]))
    s = d["scenarios"][name]
    fx = pd.DataFrame(s["ar_fx"], columns=["date", "oficial", "paralelo"]).set_index("date")
    st.line_chart(fx)
    st.write("Cambios en la configuración de programas:")
    st.dataframe(
        pd.DataFrame(s["diffs"]).astype(str) if s["diffs"] else pd.DataFrame([{"cambio": "ninguno"}]),
        hide_index=True,
        width="stretch",
    )
