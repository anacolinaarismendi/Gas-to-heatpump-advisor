"""
weather.py - Meteorological data retrieval and Heating Degree Days (HDD) calculation.

Uses the Open-Meteo Historical Weather API (backed by ERA5 / DWD observations) for
Frankfurt am Main (Lat: 50.1109, Lon: 8.6821) and applies the German VDI 2067 / VDI 3807
Gradtagzahlen (GTZ 20/15) methodology:
    - Base indoor temperature: 20.0 °C
    - Heating threshold (Heizgrenztemperatur): 15.0 °C
"""

import json
import urllib.request
from typing import Any, Dict, Optional, Tuple

import numpy as np
import pandas as pd

import config


def calculate_heating_degree_days(
    daily_temps: pd.Series,
    base_temp: float = config.HEATING_BASE_TEMP,
    limit_temp: float = config.HEATING_LIMIT_TEMP,
) -> pd.Series:
    """
    Calculate daily Heating Degree Days (Gradtagzahlen, GTZ 20/15) per VDI 2067.

    A day is a heating day when daily mean outdoor temperature < limit_temp (15 °C).
    For heating days, HDD = base_temp (20 °C) - daily_mean_temp; otherwise 0.
    """
    temps = pd.Series(daily_temps, dtype=float)
    hdd_values = np.where(temps < limit_temp, base_temp - temps, 0.0)
    return pd.Series(hdd_values, index=temps.index, dtype=float)


def fetch_frankfurt_weather_open_meteo(
    start_date: str = "2015-04-10",
    end_date: str = "2026-03-25",
    timeout: int = 8,
) -> Optional[pd.DataFrame]:
    """
    Fetch daily mean 2 m temperatures for Frankfurt am Main from Open-Meteo's
    Historical Weather Archive API and compute daily VDI 2067 HDD.

    Returns None gracefully if offline or if the API is temporarily unreachable.
    """
    url = (
        f"https://archive-api.open-meteo.com/v1/archive?"
        f"latitude={config.FRANKFURT_LATITUDE}&longitude={config.FRANKFURT_LONGITUDE}&"
        f"start_date={start_date}&end_date={end_date}&"
        f"daily=temperature_2m_mean&timezone=Europe%2FBerlin"
    )
    headers = {"User-Agent": "GasToHeatPumpAdvisor/1.0 (Frankfurt VDI2067 Model)"}
    req = urllib.request.Request(url, headers=headers)
    try:
        with urllib.request.urlopen(req, timeout=timeout) as response:
            payload = json.loads(response.read().decode("utf-8"))
        daily = payload.get("daily", {})
        if "time" in daily and "temperature_2m_mean" in daily:
            df = pd.DataFrame({
                "date": pd.to_datetime(daily["time"]),
                "temp_mean": pd.to_numeric(daily["temperature_2m_mean"], errors="coerce"),
            }).dropna()
            df["hdd"] = calculate_heating_degree_days(df["temp_mean"])
            return df
    except Exception:
        return None
    return None


def compute_interval_hdd(
    daily_weather_df: pd.DataFrame,
    intervals_df: pd.DataFrame,
) -> pd.Series:
    """
    Sum daily Frankfurt HDD across each billing interval (Fecha_Inicio, Fecha_Fin].
    """
    weather_dates = pd.to_datetime(daily_weather_df["date"])
    hdd_totals = []

    for _, row in intervals_df.iterrows():
        start_dt = pd.to_datetime(row["Fecha_Inicio"])
        end_dt = pd.to_datetime(row["Fecha_Fin"])
        mask = (weather_dates > start_dt) & (weather_dates <= end_dt)
        hdd_totals.append(round(float(daily_weather_df.loc[mask, "hdd"].sum()), 1))

    return pd.Series(hdd_totals, index=intervals_df.index, dtype=float)


def get_frankfurt_climate_summary(hdd_series: Optional[pd.Series] = None) -> Dict[str, float]:
    """
    Compute or return Frankfurt am Main HDD climatology statistics (mean, std, P10, P90).
    """
    if hdd_series is not None and len(hdd_series) >= 5:
        values = pd.Series(hdd_series, dtype=float).dropna()
        return {
            "hdd_mean": float(values.mean()),
            "hdd_std": float(values.std(ddof=1)),
            "hdd_mild_winter": float(np.percentile(values, 10)),
            "hdd_cold_winter": float(np.percentile(values, 90)),
        }

    return {
        "hdd_mean": config.HDD_MEAN,
        "hdd_std": config.HDD_STD,
        "hdd_mild_winter": config.HDD_MILD_WINTER,
        "hdd_cold_winter": config.HDD_COLD_WINTER,
    }


def enrich_consumption_with_frankfurt_hdd(
    df_consumption: pd.DataFrame,
    use_live_api: bool = True,
) -> Tuple[pd.DataFrame, Dict[str, Any]]:
    """
    Enrich historical consumption intervals with live Open-Meteo Frankfurt HDD when
    available, falling back cleanly to the precomputed Open-Meteo HDD bundled in CSV.
    """
    df = df_consumption.copy()
    source = "bundled_cache"

    if use_live_api and {"Fecha_Inicio", "Fecha_Fin"}.issubset(df.columns):
        start_date = str(pd.to_datetime(df["Fecha_Inicio"]).min().date())
        end_date = str(pd.to_datetime(df["Fecha_Fin"]).max().date())
        daily_weather = fetch_frankfurt_weather_open_meteo(start_date=start_date, end_date=end_date)

        if daily_weather is not None and not daily_weather.empty:
            live_hdd = compute_interval_hdd(daily_weather, df)
            if (live_hdd > 0).all():
                df["HDD_Frankfurt"] = live_hdd
                source = "open_meteo_live"

    climate_stats = get_frankfurt_climate_summary(df["HDD_Frankfurt"])
    climate_stats["source"] = source
    return df, climate_stats
