"""
calculations.py - Pure mathematical modeling, ML training, and economic simulations.

Implements:
1. Heating Degree Day (HDD) linear regression: Consumption = alpha * HDD + beta
2. Fitted line + prediction uncertainty band across HDD values
3. Multi-year consumption forecasting with weather & residual uncertainty range
4. 5-year economic projection under multiple carbon pricing scenarios (EU ETS-2)
5. 15-year cumulative Break-Even ROI comparison (Gas Only vs. Hybrid Heat Pump)
6. Side-by-side summary across all predefined energy price scenarios
"""

import os
from typing import Any, Dict, List, Optional

import numpy as np
import pandas as pd
from sklearn.linear_model import LinearRegression
from sklearn.metrics import mean_squared_error, r2_score

import config


def load_consumption_data(
    csv_path: str = "data/historical_consumption.csv",
    excel_fallback: str = "data/export_zaehlerstandshistorie_891288_20261003.xlsx",
) -> pd.DataFrame:
    """
    Load sanitized historical gas consumption dataset (annual billing intervals
    with Frankfurt am Main Heating Degree Days). Falls back to local raw Excel
    only if the sanitized CSV is absent.
    """
    if os.path.exists(csv_path):
        return pd.read_csv(csv_path)

    if os.path.exists(excel_fallback):
        df_raw = pd.read_excel(excel_fallback)
        df_raw = df_raw.rename(columns={
            "Unnamed: 0": "Fecha",
            "Unnamed: 4": "Zaehlerstand",
            "Unnamed: 5": "Verbrauch",
        })
        df_raw = df_raw[["Fecha", "Verbrauch"]].dropna()
        df_raw["Fecha"] = pd.to_datetime(df_raw["Fecha"], format="%d.%m.%Y", errors="coerce")
        df_raw["Verbrauch"] = pd.to_numeric(df_raw["Verbrauch"], errors="coerce")
        df_raw = df_raw.dropna().sort_values("Fecha").reset_index(drop=True)
        df_raw["Anio"] = df_raw["Fecha"].dt.year
        df_recent = df_raw[df_raw["Anio"] >= (df_raw["Anio"].max() - 10)].copy()
        df_recent = df_recent.rename(columns={"Verbrauch": "Verbrauch_m3"})
        df_recent["HDD_Frankfurt"] = config.HDD_MEAN
        return df_recent

    raise FileNotFoundError(f"Neither {csv_path} nor {excel_fallback} was found.")


def train_temperature_model(df: pd.DataFrame) -> Dict[str, Any]:
    """
    Train LinearRegression of gas consumption against Frankfurt Heating Degree Days (HDD).

    Physical model:
        Verbrauch (m³) = alpha * HDD + beta
        - alpha: thermal heat-loss sensitivity of the building envelope (m³ / HDD)
        - beta: weather-independent baseline load (domestic hot water / Warmwasser, m³)
    """
    X = df[["HDD_Frankfurt"]].to_numpy(dtype=float)
    y = df["Verbrauch_m3"].to_numpy(dtype=float)

    model = LinearRegression()
    model.fit(X, y)

    y_pred = model.predict(X)
    r2 = float(r2_score(y, y_pred))
    rmse = float(np.sqrt(mean_squared_error(y, y_pred)))
    residuals = y - y_pred
    dof = max(len(residuals) - 2, 1)
    std_resid = float(np.sqrt(np.sum(residuals ** 2) / dof))

    x_flat = X.ravel()
    return {
        "model": model,
        "alpha": float(model.coef_[0]),
        "beta": float(model.intercept_),
        "r2": r2,
        "rmse": rmse,
        "std_resid": std_resid,
        "residuals": residuals,
        "n_samples": len(df),
        "hdd_mean_train": float(np.mean(x_flat)),
        "hdd_sum_sq_dev": float(np.sum((x_flat - np.mean(x_flat)) ** 2)),
    }


def predict_regression_curve(
    model_info: Dict[str, Any],
    hdd_min: float,
    hdd_max: float,
    n_points: int = 50,
    z_score: float = 1.645,
) -> pd.DataFrame:
    """
    Evaluate the fitted LinearRegression line and its ~90% prediction band across
    a grid of HDD values (used for plotting without requiring statsmodels).
    """
    hdd_grid = np.linspace(hdd_min, hdd_max, n_points)
    model = model_info["model"]
    y_hat = model.predict(hdd_grid.reshape(-1, 1))

    n = max(int(model_info.get("n_samples", 2)), 2)
    s = float(model_info.get("std_resid", 0.0))
    x_bar = float(model_info.get("hdd_mean_train", float(np.mean(hdd_grid))))
    sxx = float(model_info.get("hdd_sum_sq_dev", 1.0))

    if sxx > 0:
        se_pred = s * np.sqrt(1.0 + (1.0 / n) + ((hdd_grid - x_bar) ** 2) / sxx)
    else:
        se_pred = np.full_like(hdd_grid, s)

    return pd.DataFrame({
        "HDD_Frankfurt": hdd_grid,
        "Verbrauch_Pred": y_hat,
        "Verbrauch_Lower": np.maximum(0.0, y_hat - z_score * se_pred),
        "Verbrauch_Upper": y_hat + z_score * se_pred,
    })


def predict_consumption_with_uncertainty(
    model_info: Dict[str, Any],
    years: List[int] = config.YEARS_5Y,
    custom_hdd_mean: Optional[float] = None,
    custom_hdd_mild: Optional[float] = None,
    custom_hdd_cold: Optional[float] = None,
) -> pd.DataFrame:
    """
    Project annual gas consumption with an uncertainty range combining:
    1. Weather variability: Mild winter (~P10 HDD) vs. Typical vs. Harsh winter (~P90 HDD)
    2. Regression residual standard error (±0.5 * std_resid cushion)
    """
    model = model_info["model"]
    std_resid = float(model_info.get("std_resid", 0.0))

    hdd_mean = custom_hdd_mean if custom_hdd_mean is not None else config.HDD_MEAN
    hdd_mild = custom_hdd_mild if custom_hdd_mild is not None else config.HDD_MILD_WINTER
    hdd_cold = custom_hdd_cold if custom_hdd_cold is not None else config.HDD_COLD_WINTER

    pred_mean = float(model.predict([[hdd_mean]])[0])
    pred_mild = float(model.predict([[hdd_mild]])[0])
    pred_cold = float(model.predict([[hdd_cold]])[0])

    lower_bound = max(0.0, pred_mild - 0.5 * std_resid)
    upper_bound = pred_cold + 0.5 * std_resid

    records = [
        {
            "Anio": yr,
            "Consumo_m3_Estimado": pred_mean,
            "Consumo_m3_Min": lower_bound,
            "Consumo_m3_Max": upper_bound,
            "HDD_Base": hdd_mean,
            "HDD_Mild": hdd_mild,
            "HDD_Cold": hdd_cold,
        }
        for yr in years
    ]
    return pd.DataFrame(records)


def simulate_5year_economic_projection(
    consumption_df: pd.DataFrame,
    scenario_key: str = "peor_caso",
    custom_prices_m3: Optional[List[float]] = None,
) -> pd.DataFrame:
    """
    Project 5-year annual gas costs under the selected energy price scenario
    together with lower/upper weather-and-model uncertainty bounds.
    """
    df = consumption_df.copy()
    if custom_prices_m3 is not None and len(custom_prices_m3) >= len(df):
        prices_m3 = list(custom_prices_m3[: len(df)])
    else:
        scenario = config.PRICE_SCENARIOS.get(scenario_key, config.PRICE_SCENARIOS["peor_caso"])
        prices_m3 = list(scenario["gas_m3"][: len(df)])

    df["Precio_Est_m3_EUR"] = prices_m3
    df["Precio_Est_kWh_EUR"] = [p / config.FACTOR_KWH_POR_M3 for p in prices_m3]
    df["Costo_Total_EUR"] = df["Consumo_m3_Estimado"] * df["Precio_Est_m3_EUR"]
    df["Costo_Min_EUR"] = df["Consumo_m3_Min"] * df["Precio_Est_m3_EUR"]
    df["Costo_Max_EUR"] = df["Consumo_m3_Max"] * df["Precio_Est_m3_EUR"]

    return df


def simulate_15year_comparison(
    model_info: Dict[str, Any],
    scenario_key: str = "peor_caso",
    gas_capex: float = config.COSTO_INSTALACION_GAS,
    hybrid_capex: float = config.COSTO_INSTALACION_HIBRIDO,
    subsidy_pct: float = config.SUBVENCION_HIBRIDO_PCT,
    custom_gas_m3: Optional[List[float]] = None,
    custom_elec_kwh: Optional[float] = None,
    climate_stats: Optional[Dict[str, Any]] = None,
) -> pd.DataFrame:
    """
    15-year cumulative lifecycle cost & Break-Even ROI comparison:
    - Option 1: Gas Only (Capex + 100% gas bills)
    - Option 2: Hybrid Heat Pump without subsidy (Capex + 80% HP / 20% gas bills)
    - Option 3: Hybrid Heat Pump with subsidy (Net Capex + 80% HP / 20% gas bills)
    """
    years = config.YEARS_15Y
    climate = climate_stats or {}
    pred_df = predict_consumption_with_uncertainty(
        model_info,
        years=years,
        custom_hdd_mean=climate.get("hdd_mean"),
        custom_hdd_mild=climate.get("hdd_mild_winter"),
        custom_hdd_cold=climate.get("hdd_cold_winter"),
    )

    scenario = config.PRICE_SCENARIOS.get(scenario_key, config.PRICE_SCENARIOS["peor_caso"])
    if custom_gas_m3 is not None and len(custom_gas_m3) >= len(years):
        prices_gas_m3 = list(custom_gas_m3[: len(years)])
    else:
        prices_gas_m3 = list(scenario["gas_m3"][: len(years)])

    elec_kwh = custom_elec_kwh if custom_elec_kwh is not None else float(scenario["elec_kwh"])

    df = pred_df.copy()
    df["Precio_Gas_m3"] = prices_gas_m3
    df["Precio_Elec_kWh"] = elec_kwh

    # Option 1: Gas Only
    df["Gasto_Anual_Solo_Gas"] = df["Consumo_m3_Estimado"] * df["Precio_Gas_m3"]
    df["Gasto_Anual_Solo_Gas_Min"] = df["Consumo_m3_Min"] * df["Precio_Gas_m3"]
    df["Gasto_Anual_Solo_Gas_Max"] = df["Consumo_m3_Max"] * df["Precio_Gas_m3"]
    df["Acumulado_Solo_Gas"] = gas_capex + df["Gasto_Anual_Solo_Gas"].cumsum()
    df["Acumulado_Solo_Gas_Min"] = gas_capex + df["Gasto_Anual_Solo_Gas_Min"].cumsum()
    df["Acumulado_Solo_Gas_Max"] = gas_capex + df["Gasto_Anual_Solo_Gas_Max"].cumsum()

    # Hybrid system energy split (80% heat pump @ COP 3.5 + 20% peak gas)
    df["Demanda_Calor_kWh"] = df["Consumo_m3_Estimado"] * config.FACTOR_KWH_POR_M3
    df["Elec_WP_kWh"] = (df["Demanda_Calor_kWh"] * config.CUOTA_CALOR_WP) / config.COP_BOMBA_CALOR
    df["Gas_Hibrido_m3"] = df["Consumo_m3_Estimado"] * config.CUOTA_CALOR_GAS_HIBRIDO

    df["Gasto_Anual_Hibrido"] = (
        df["Elec_WP_kWh"] * df["Precio_Elec_kWh"]
        + df["Gas_Hibrido_m3"] * df["Precio_Gas_m3"]
    )

    # Uncertainty bounds for hybrid annual bill
    for suffix, cons_col in [("Min", "Consumo_m3_Min"), ("Max", "Consumo_m3_Max")]:
        demanda = df[cons_col] * config.FACTOR_KWH_POR_M3
        elec = (demanda * config.CUOTA_CALOR_WP) / config.COP_BOMBA_CALOR
        gas_hib = df[cons_col] * config.CUOTA_CALOR_GAS_HIBRIDO
        df[f"Gasto_Anual_Hibrido_{suffix}"] = (
            elec * df["Precio_Elec_kWh"] + gas_hib * df["Precio_Gas_m3"]
        )

    # Option 2: Hybrid without subsidy
    capex_hib_sin = hybrid_capex
    df["Acumulado_Hibrido_Sin_Sub"] = capex_hib_sin + df["Gasto_Anual_Hibrido"].cumsum()
    df["Acumulado_Hibrido_Sin_Sub_Min"] = capex_hib_sin + df["Gasto_Anual_Hibrido_Min"].cumsum()
    df["Acumulado_Hibrido_Sin_Sub_Max"] = capex_hib_sin + df["Gasto_Anual_Hibrido_Max"].cumsum()

    # Option 3: Hybrid with subsidy
    capex_hib_con = hybrid_capex * (1.0 - subsidy_pct)
    df["Acumulado_Hibrido_Con_Sub"] = capex_hib_con + df["Gasto_Anual_Hibrido"].cumsum()
    df["Acumulado_Hibrido_Con_Sub_Min"] = capex_hib_con + df["Gasto_Anual_Hibrido_Min"].cumsum()
    df["Acumulado_Hibrido_Con_Sub_Max"] = capex_hib_con + df["Gasto_Anual_Hibrido_Max"].cumsum()

    df["Ahorro_Anual_Factura"] = df["Gasto_Anual_Solo_Gas"] - df["Gasto_Anual_Hibrido"]
    return df


def find_break_even_point(
    df_15y: pd.DataFrame,
    gas_col: str = "Acumulado_Solo_Gas",
    hybrid_col: str = "Acumulado_Hibrido_Con_Sub",
) -> Dict[str, Any]:
    """
    Identify the first year when cumulative hybrid cost becomes <= gas-only cost.
    """
    diff = df_15y[gas_col] - df_15y[hybrid_col]
    crossing_years = df_15y[diff >= 0]

    if not crossing_years.empty:
        break_even_year = int(crossing_years.iloc[0]["Anio"])
        years_from_start = break_even_year - int(df_15y.iloc[0]["Anio"]) + 1
    else:
        break_even_year = None
        years_from_start = None

    net_savings_15y = float(df_15y.iloc[-1][gas_col] - df_15y.iloc[-1][hybrid_col])

    return {
        "break_even_year": break_even_year,
        "years_from_start": years_from_start,
        "net_savings_15y": net_savings_15y,
    }


def compare_all_scenarios(
    model_info: Dict[str, Any],
    gas_capex: float = config.COSTO_INSTALACION_GAS,
    hybrid_capex: float = config.COSTO_INSTALACION_HIBRIDO,
    subsidy_pct: float = config.SUBVENCION_HIBRIDO_PCT,
    climate_stats: Optional[Dict[str, Any]] = None,
) -> pd.DataFrame:
    """
    Evaluate and summarize all predefined price scenarios side by side so users
    can compare Gas vs. Hybrid across different energy-price futures at once.
    """
    rows = []
    for sc_key, sc_cfg in config.PRICE_SCENARIOS.items():
        sim = simulate_15year_comparison(
            model_info,
            scenario_key=sc_key,
            gas_capex=gas_capex,
            hybrid_capex=hybrid_capex,
            subsidy_pct=subsidy_pct,
            climate_stats=climate_stats,
        )
        be_sub = find_break_even_point(sim, hybrid_col="Acumulado_Hibrido_Con_Sub")
        be_nosub = find_break_even_point(sim, hybrid_col="Acumulado_Hibrido_Sin_Sub")
        rows.append({
            "scenario_id": sc_key,
            "gas_range_ct_kwh": f"{sc_cfg['gas_m3'][0] * 10:.0f} → {sc_cfg['gas_m3'][-1] * 10:.1f}",
            "elec_ct_kwh": sc_cfg["elec_kwh"] * 100.0,
            "total_gas_15y": float(sim.iloc[-1]["Acumulado_Solo_Gas"]),
            "total_hybrid_sub_15y": float(sim.iloc[-1]["Acumulado_Hibrido_Con_Sub"]),
            "total_hybrid_nosub_15y": float(sim.iloc[-1]["Acumulado_Hibrido_Sin_Sub"]),
            "breakeven_sub_year": be_sub["break_even_year"],
            "breakeven_nosub_year": be_nosub["break_even_year"],
            "net_savings_sub_15y": be_sub["net_savings_15y"],
        })
    return pd.DataFrame(rows)
