"""
app.py - Gas Consumption Prediction & Hybrid Heating ROI Calculator.

Interactive Streamlit application modeling building gas demand with Frankfurt
Heating Degree Days (Open-Meteo / VDI 2067), uncertainty bands, multi-scenario
EU ETS-2 carbon pricing, and 15-year lifecycle break-even analysis.
"""

import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

import config
from calculations import (
    compare_all_scenarios,
    find_break_even_point,
    load_consumption_data,
    predict_consumption_with_uncertainty,
    predict_regression_curve,
    simulate_5year_economic_projection,
    simulate_15year_comparison,
    train_temperature_model,
)
from translations import LANG_CODES, SUPPORTED_LANGUAGES, get_translation
from weather import enrich_consumption_with_frankfurt_hdd

st.set_page_config(
    page_title="Gas Prediction & Hybrid Heating ROI (Frankfurt)",
    page_icon="🔥",
    layout="wide",
)


@st.cache_data(ttl=86400, show_spinner=False)
def get_enriched_historical_data():
    """Load sanitized historical readings and enrich with live Open-Meteo Frankfurt HDD."""
    raw_df = load_consumption_data()
    return enrich_consumption_with_frankfurt_hdd(raw_df, use_live_api=True)


# ==============================================================================
# SIDEBAR CONFIGURATION & CONTROLS
# ==============================================================================
lang = st.sidebar.selectbox(
    "🌐 Language / Idioma / Sprache",
    SUPPORTED_LANGUAGES,
)
lang_code = LANG_CODES[lang]


def t(key: str, **kwargs) -> str:
    return get_translation(key, lang=lang, **kwargs)


df_anual, climate_stats = get_enriched_historical_data()

st.sidebar.markdown("---")
st.sidebar.header(t("sidebar_settings"))

scenario_names = {
    sc_id: sc_cfg[f"name_{lang_code}"]
    for sc_id, sc_cfg in config.PRICE_SCENARIOS.items()
}
scenario_names["personalizado"] = t("custom_scenario_name")

selected_scenario_id = st.sidebar.radio(
    t("scenario_label"),
    options=list(scenario_names.keys()),
    format_func=lambda x: scenario_names[x],
)

custom_gas_prices = None
custom_elec_price = None

if selected_scenario_id == "personalizado":
    st.sidebar.subheader(t("custom_params_title"))
    p_start = st.sidebar.slider(t("slider_gas_start"), 0.80, 2.50, 1.40, 0.05)
    p_end = st.sidebar.slider(t("slider_gas_end"), 1.00, 3.50, 2.20, 0.05)
    custom_elec_price = st.sidebar.slider(t("slider_elec"), 0.15, 0.50, 0.30, 0.01)
    custom_gas_prices = list(np.linspace(p_start, p_end, 5)) + [p_end] * 10
else:
    st.sidebar.info(config.PRICE_SCENARIOS[selected_scenario_id][f"desc_{lang_code}"])

subsidy_pct = st.sidebar.slider(
    t("slider_subsidy"),
    min_value=0,
    max_value=70,
    value=int(round(config.SUBVENCION_HIBRIDO_PCT * 100)),
    step=5,
    format="%d%%",
) / 100.0
hybrid_capex_net = config.COSTO_INSTALACION_HIBRIDO * (1.0 - subsidy_pct)

with st.sidebar.expander(t("assumptions_title")):
    st.markdown(
        t(
            "assumptions_body",
            gas_capex=config.COSTO_INSTALACION_GAS,
            hybrid_capex=config.COSTO_INSTALACION_HIBRIDO,
            subsidy_pct=subsidy_pct,
            hybrid_net=hybrid_capex_net,
            cop=config.COP_BOMBA_CALOR,
            wp_share=config.CUOTA_CALOR_WP,
            gas_share=config.CUOTA_CALOR_GAS_HIBRIDO,
            hdd_mean=climate_stats["hdd_mean"],
            hdd_mild=climate_stats["hdd_mild_winter"],
            hdd_cold=climate_stats["hdd_cold_winter"],
        )
    )

if climate_stats.get("source") == "open_meteo_live":
    st.sidebar.caption(t("weather_live"))
else:
    st.sidebar.caption(t("weather_cached"))

# ==============================================================================
# MAIN HEADER & MODEL FITTING
# ==============================================================================
st.title(t("title"))
st.markdown(t("intro"))

model_info = train_temperature_model(df_anual)

# ==============================================================================
# SECTION 1: HISTORICAL DATA & THERMAL SENSITIVITY
# ==============================================================================
st.header(t("sec1"))
st.info(t("hdd_expl"))

col_h1, col_h2 = st.columns(2)

with col_h1:
    fig_hist = px.bar(
        df_anual,
        x="Anio",
        y="Verbrauch_m3",
        title=t("chart1_sub"),
        labels={"Anio": t("x_axis"), "Verbrauch_m3": t("consumption_axis")},
        text_auto=".0f",
    )
    fig_hist.update_traces(marker_color="#1f77b4")
    st.plotly_chart(fig_hist, width="stretch")

with col_h2:
    curve_df = predict_regression_curve(
        model_info,
        hdd_min=float(df_anual["HDD_Frankfurt"].min()) - 100.0,
        hdd_max=float(df_anual["HDD_Frankfurt"].max()) + 100.0,
    )
    fig_scatter = go.Figure()
    fig_scatter.add_trace(
        go.Scatter(
            x=curve_df["HDD_Frankfurt"],
            y=curve_df["Verbrauch_Upper"],
            mode="lines",
            line=dict(width=0),
            showlegend=False,
            hoverinfo="skip",
        )
    )
    fig_scatter.add_trace(
        go.Scatter(
            x=curve_df["HDD_Frankfurt"],
            y=curve_df["Verbrauch_Lower"],
            mode="lines",
            line=dict(width=0),
            fill="tonexty",
            fillcolor="rgba(255, 127, 14, 0.16)",
            name=t("pred_band_label"),
        )
    )
    fig_scatter.add_trace(
        go.Scatter(
            x=curve_df["HDD_Frankfurt"],
            y=curve_df["Verbrauch_Pred"],
            mode="lines",
            line=dict(color="#1f77b4", width=2.5),
            name=t("regression_line_label"),
        )
    )
    fig_scatter.add_trace(
        go.Scatter(
            x=df_anual["HDD_Frankfurt"],
            y=df_anual["Verbrauch_m3"],
            mode="markers+text",
            text=df_anual["Anio"].astype(str),
            textposition="top center",
            marker=dict(size=10, color="#ff7f0e"),
            name=t("observed_label"),
        )
    )
    fig_scatter.update_layout(
        title=t("chart1"),
        xaxis_title=t("hdd_axis"),
        yaxis_title=t("consumption_axis"),
        hovermode="closest",
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1),
    )
    st.plotly_chart(fig_scatter, width="stretch")

# ==============================================================================
# SECTION 2: PHYSICAL MACHINE LEARNING MODEL (LINEAR REGRESSION)
# ==============================================================================
st.header(t("sec2"))
st.write(t("training"))
st.success(t("success"))

m_col1, m_col2, m_col3 = st.columns(3)
with m_col1:
    st.metric(
        t("alpha_metric"),
        f"{model_info['alpha']:.2f} m³/HDD",
        help=t("alpha_desc"),
    )
    st.caption(t("alpha_desc"))

with m_col2:
    st.metric(
        t("beta_metric"),
        f"{model_info['beta']:.0f} m³",
        help=t("beta_desc"),
    )
    st.caption(t("beta_desc"))

with m_col3:
    st.metric(
        t("r2_metric"),
        f"{model_info['r2']:.2%}",
        f"RMSE: {model_info['rmse']:.0f} m³",
    )
    st.caption(t("r2_desc", n_samples=model_info["n_samples"]))

with st.expander(t("why_linear_title")):
    st.markdown(t("why_linear_body"))

# ==============================================================================
# SECTION 3: 5-YEAR CONSUMPTION FORECAST WITH UNCERTAINTY BAND
# ==============================================================================
st.header(t("sec3"))
st.markdown(
    t(
        "uncertainty_intro",
        hdd_mean=climate_stats["hdd_mean"],
        hdd_mild=climate_stats["hdd_mild_winter"],
        hdd_cold=climate_stats["hdd_cold_winter"],
    )
)

pred_df_5 = predict_consumption_with_uncertainty(
    model_info,
    years=config.YEARS_5Y,
    custom_hdd_mean=climate_stats["hdd_mean"],
    custom_hdd_mild=climate_stats["hdd_mild_winter"],
    custom_hdd_cold=climate_stats["hdd_cold_winter"],
)

active_scenario_key = (
    selected_scenario_id if selected_scenario_id != "personalizado" else "peor_caso"
)

proj_df_5 = simulate_5year_economic_projection(
    pred_df_5,
    scenario_key=active_scenario_key,
    custom_prices_m3=custom_gas_prices[:5] if custom_gas_prices else None,
)

band_label = t("range_band_label", mild=t("mild_label"), cold=t("cold_label"))

fig_pred_env = go.Figure()
fig_pred_env.add_trace(
    go.Scatter(
        x=proj_df_5["Anio"],
        y=proj_df_5["Consumo_m3_Max"],
        mode="lines",
        line=dict(width=0),
        showlegend=False,
        name=t("cold_label"),
    )
)
fig_pred_env.add_trace(
    go.Scatter(
        x=proj_df_5["Anio"],
        y=proj_df_5["Consumo_m3_Min"],
        mode="lines",
        line=dict(width=0),
        fill="tonexty",
        fillcolor="rgba(31, 119, 180, 0.20)",
        name=band_label,
    )
)
fig_pred_env.add_trace(
    go.Scatter(
        x=proj_df_5["Anio"],
        y=proj_df_5["Consumo_m3_Estimado"],
        mode="lines+markers+text",
        text=[f"{v:,.0f} m³" for v in proj_df_5["Consumo_m3_Estimado"]],
        textposition="top center",
        line=dict(color="#1f77b4", width=3),
        name=t("typical_label"),
    )
)
fig_pred_env.update_layout(
    title=t("chart2"),
    xaxis_title=t("x_axis"),
    yaxis_title=t("consumption_axis"),
    hovermode="x unified",
)
st.plotly_chart(fig_pred_env, width="stretch")

# ==============================================================================
# SECTION 4: 5-YEAR ECONOMIC PROJECTION
# ==============================================================================
st.header(t("sec4"))
st.warning(t("ets2_note"))

col_e1, col_e2 = st.columns([3, 2])

with col_e1:
    st.subheader(t("table_proj"))
    col_year = t("x_axis")
    col_min_m3 = t("col_min_m3")
    col_exp_m3 = t("col_exp_m3")
    col_max_m3 = t("col_max_m3")
    col_price = t("col_price_m3")
    col_min_eur = t("col_min_eur")
    col_exp_eur = t("col_exp_eur")
    col_max_eur = t("col_max_eur")

    table_display = proj_df_5[
        [
            "Anio",
            "Consumo_m3_Min",
            "Consumo_m3_Estimado",
            "Consumo_m3_Max",
            "Precio_Est_m3_EUR",
            "Costo_Min_EUR",
            "Costo_Total_EUR",
            "Costo_Max_EUR",
        ]
    ].copy()
    table_display.columns = [
        col_year,
        col_min_m3,
        col_exp_m3,
        col_max_m3,
        col_price,
        col_min_eur,
        col_exp_eur,
        col_max_eur,
    ]
    st.dataframe(
        table_display.style.format(
            {
                col_min_m3: "{:,.0f}",
                col_exp_m3: "{:,.0f}",
                col_max_m3: "{:,.0f}",
                col_price: "{:.2f} €",
                col_min_eur: "{:,.0f} €",
                col_exp_eur: "{:,.0f} €",
                col_max_eur: "{:,.0f} €",
            }
        ),
        width="stretch",
        hide_index=True,
    )

with col_e2:
    st.subheader(t("summary"))
    gasto_total_esperado = float(proj_df_5["Costo_Total_EUR"].sum())
    gasto_total_min = float(proj_df_5["Costo_Min_EUR"].sum())
    gasto_total_max = float(proj_df_5["Costo_Max_EUR"].sum())

    costo_2031_esperado = float(proj_df_5.iloc[-1]["Costo_Total_EUR"])
    costo_2031_max = float(proj_df_5.iloc[-1]["Costo_Max_EUR"])

    st.metric(
        t("total_spend"),
        f"{gasto_total_esperado:,.0f} €",
        t("range_delta", low=gasto_total_min, high=gasto_total_max),
        delta_color="off",
    )
    st.metric(
        t("annual_cost"),
        f"{costo_2031_esperado:,.0f} €",
        t("cold_winter_delta", high=costo_2031_max),
        delta_color="off",
    )
    st.write(
        t(
            "monthly_warn",
            monthly_cost=costo_2031_max / 12.0,
            annual_cost=costo_2031_max,
        )
    )

fig_costo_env = go.Figure()
fig_costo_env.add_trace(
    go.Scatter(
        x=proj_df_5["Anio"],
        y=proj_df_5["Costo_Max_EUR"],
        mode="lines",
        line=dict(width=0),
        showlegend=False,
    )
)
fig_costo_env.add_trace(
    go.Scatter(
        x=proj_df_5["Anio"],
        y=proj_df_5["Costo_Min_EUR"],
        mode="lines",
        line=dict(width=0),
        fill="tonexty",
        fillcolor="rgba(214, 39, 40, 0.20)",
        name=band_label,
    )
)
fig_costo_env.add_trace(
    go.Scatter(
        x=proj_df_5["Anio"],
        y=proj_df_5["Costo_Total_EUR"],
        mode="lines+markers+text",
        text=[f"{c:,.0f} €" for c in proj_df_5["Costo_Total_EUR"]],
        textposition="top center",
        line=dict(color="#d62728", width=3),
        name=t("expected_cost_label"),
    )
)
fig_costo_env.update_layout(
    title=t("chart3"),
    xaxis_title=t("x_axis"),
    yaxis_title=t("annual_spend_axis"),
    hovermode="x unified",
)
st.plotly_chart(fig_costo_env, width="stretch")

st.markdown("---")

# ==============================================================================
# SECTION 5: 15-YEAR GAS VS. HYBRID INVESTMENT & MULTI-SCENARIO COMPARISON
# ==============================================================================
st.header(t("sec5"))
st.markdown(
    t(
        "comp_intro",
        gas_capex=config.COSTO_INSTALACION_GAS,
        hybrid_capex=config.COSTO_INSTALACION_HIBRIDO,
        subsidy_pct=subsidy_pct,
        hybrid_con_sub=hybrid_capex_net,
    )
)

sim_15y = simulate_15year_comparison(
    model_info,
    scenario_key=active_scenario_key,
    gas_capex=config.COSTO_INSTALACION_GAS,
    hybrid_capex=config.COSTO_INSTALACION_HIBRIDO,
    subsidy_pct=subsidy_pct,
    custom_gas_m3=custom_gas_prices if custom_gas_prices else None,
    custom_elec_kwh=custom_elec_price if custom_elec_price is not None else None,
    climate_stats=climate_stats,
)

be_info = find_break_even_point(sim_15y)

fig_comparativa = go.Figure()

# Option 1: Gas Only + uncertainty band
fig_comparativa.add_trace(
    go.Scatter(
        x=sim_15y["Anio"],
        y=sim_15y["Acumulado_Solo_Gas_Max"],
        mode="lines",
        line=dict(width=0),
        showlegend=False,
        hoverinfo="skip",
    )
)
fig_comparativa.add_trace(
    go.Scatter(
        x=sim_15y["Anio"],
        y=sim_15y["Acumulado_Solo_Gas_Min"],
        mode="lines",
        line=dict(width=0),
        fill="tonexty",
        fillcolor="rgba(214, 39, 40, 0.14)",
        showlegend=False,
        hoverinfo="skip",
    )
)
fig_comparativa.add_trace(
    go.Scatter(
        x=sim_15y["Anio"],
        y=sim_15y["Acumulado_Solo_Gas"],
        mode="lines+markers",
        name=t("opt1", gas_capex_k=config.COSTO_INSTALACION_GAS / 1000.0),
        line=dict(color="#d62728", width=3),
    )
)

# Option 2: Hybrid without subsidy
fig_comparativa.add_trace(
    go.Scatter(
        x=sim_15y["Anio"],
        y=sim_15y["Acumulado_Hibrido_Sin_Sub"],
        mode="lines+markers",
        name=t("opt2_no", hybrid_capex_k=config.COSTO_INSTALACION_HIBRIDO / 1000.0),
        line=dict(color="#ff7f0e", dash="dash", width=2.5),
    )
)

# Option 3: Hybrid with subsidy + uncertainty band
fig_comparativa.add_trace(
    go.Scatter(
        x=sim_15y["Anio"],
        y=sim_15y["Acumulado_Hibrido_Con_Sub_Max"],
        mode="lines",
        line=dict(width=0),
        showlegend=False,
        hoverinfo="skip",
    )
)
fig_comparativa.add_trace(
    go.Scatter(
        x=sim_15y["Anio"],
        y=sim_15y["Acumulado_Hibrido_Con_Sub_Min"],
        mode="lines",
        line=dict(width=0),
        fill="tonexty",
        fillcolor="rgba(44, 160, 44, 0.14)",
        showlegend=False,
        hoverinfo="skip",
    )
)
fig_comparativa.add_trace(
    go.Scatter(
        x=sim_15y["Anio"],
        y=sim_15y["Acumulado_Hibrido_Con_Sub"],
        mode="lines+markers",
        name=t(
            "opt2_yes",
            subsidy_pct=subsidy_pct,
            hybrid_con_sub_k=hybrid_capex_net / 1000.0,
        ),
        line=dict(color="#2ca02c", width=3),
    )
)

if be_info["break_even_year"] is not None:
    be_row = sim_15y[sim_15y["Anio"] == be_info["break_even_year"]].iloc[0]
    fig_comparativa.add_annotation(
        x=be_info["break_even_year"],
        y=be_row["Acumulado_Hibrido_Con_Sub"],
        text=f"Break-Even ({be_info['break_even_year']})",
        showarrow=True,
        arrowhead=2,
        arrowcolor="#2ca02c",
        arrowsize=1.5,
        ax=0,
        ay=-45,
        bgcolor="white",
        bordercolor="#2ca02c",
        borderwidth=2,
        font=dict(color="#1a1a1a"),
    )

fig_comparativa.update_layout(
    title=t("chart4"),
    xaxis_title=t("x_axis"),
    yaxis_title=t("y_axis"),
    hovermode="x unified",
    legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1),
)
st.plotly_chart(fig_comparativa, width="stretch")

if be_info["break_even_year"] is not None:
    st.success(
        f"**{t('conc_title')}**\n\n"
        f"{t('conc_1', subsidy_pct=subsidy_pct, break_even_year=be_info['break_even_year'], years_from_start=be_info['years_from_start'])}\n\n"
        f"{t('conc_2', net_savings=be_info['net_savings_15y'])}"
    )
else:
    st.info(
        f"**{t('conc_title')}**\n\n"
        f"{t('conc_no_breakeven', net_savings=be_info['net_savings_15y'])}"
    )

# Side-by-side comparison across all predefined price scenarios
st.subheader(t("multi_scenario_title"))
all_scenarios_df = compare_all_scenarios(
    model_info,
    gas_capex=config.COSTO_INSTALACION_GAS,
    hybrid_capex=config.COSTO_INSTALACION_HIBRIDO,
    subsidy_pct=subsidy_pct,
    climate_stats=climate_stats,
)

all_scenarios_display = pd.DataFrame({
    t("col_scenario"): [
        config.PRICE_SCENARIOS[sid][f"name_{lang_code}"]
        for sid in all_scenarios_df["scenario_id"]
    ],
    t("col_gas_traj"): all_scenarios_df["gas_range_ct_kwh"],
    t("col_elec_ct"): all_scenarios_df["elec_ct_kwh"],
    t("col_gas_15y"): all_scenarios_df["total_gas_15y"],
    t("col_hib_sub_15y"): all_scenarios_df["total_hybrid_sub_15y"],
    t("col_be_sub"): [
        str(int(y)) if pd.notna(y) else t("beyond_15y")
        for y in all_scenarios_df["breakeven_sub_year"]
    ],
    t("col_be_nosub"): [
        str(int(y)) if pd.notna(y) else t("beyond_15y")
        for y in all_scenarios_df["breakeven_nosub_year"]
    ],
    t("col_savings_15y"): all_scenarios_df["net_savings_sub_15y"],
})

st.dataframe(
    all_scenarios_display.style.format(
        {
            t("col_elec_ct"): "{:.0f}",
            t("col_gas_15y"): "{:,.0f} €",
            t("col_hib_sub_15y"): "{:,.0f} €",
            t("col_savings_15y"): "{:+,.0f} €",
        }
    ),
    width="stretch",
    hide_index=True,
)
