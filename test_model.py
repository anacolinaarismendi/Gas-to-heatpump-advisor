"""
test_model.py - Unit tests for weather HDD, modeling, uncertainty, scenarios, and assumptions.
"""

import json
import unittest

import pandas as pd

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
from translations import SUPPORTED_LANGUAGES, get_translation
from weather import calculate_heating_degree_days, compute_interval_hdd, get_frankfurt_climate_summary


class TestHeatingModel(unittest.TestCase):
    def test_heating_degree_days_vdi2067(self):
        temps = pd.Series([10.0, 16.0, -2.0, 15.0])
        hdd = calculate_heating_degree_days(temps, base_temp=20.0, limit_temp=15.0)
        self.assertIsInstance(hdd, pd.Series)
        self.assertAlmostEqual(hdd.iloc[0], 10.0)
        self.assertAlmostEqual(hdd.iloc[1], 0.0)
        self.assertAlmostEqual(hdd.iloc[2], 22.0)
        self.assertAlmostEqual(hdd.iloc[3], 0.0)

    def test_compute_interval_hdd(self):
        daily = pd.DataFrame({
            "date": pd.date_range("2025-01-01", "2025-01-05", freq="D"),
            "hdd": [10.0, 12.0, 15.0, 8.0, 5.0],
        })
        intervals = pd.DataFrame({
            "Fecha_Inicio": ["2025-01-01"],
            "Fecha_Fin": ["2025-01-04"],
        })
        totals = compute_interval_hdd(daily, intervals)
        # (2025-01-01, 2025-01-04] -> days Jan 2, 3, 4 = 12 + 15 + 8 = 35.0
        self.assertAlmostEqual(totals.iloc[0], 35.0)

    def test_load_and_train_temperature_model(self):
        df = load_consumption_data()
        self.assertGreaterEqual(len(df), 10)
        self.assertIn("HDD_Frankfurt", df.columns)
        self.assertIn("Verbrauch_m3", df.columns)

        model_info = train_temperature_model(df)
        self.assertGreater(model_info["alpha"], 0.0)
        self.assertGreater(model_info["beta"], 0.0)
        self.assertGreater(model_info["r2"], 0.20)

    def test_regression_curve_and_uncertainty_range(self):
        df = load_consumption_data()
        model_info = train_temperature_model(df)
        climate = get_frankfurt_climate_summary(df["HDD_Frankfurt"])

        curve = predict_regression_curve(model_info, 2500.0, 3600.0)
        self.assertTrue((curve["Verbrauch_Lower"] < curve["Verbrauch_Pred"]).all())
        self.assertTrue((curve["Verbrauch_Upper"] > curve["Verbrauch_Pred"]).all())

        pred_df = predict_consumption_with_uncertainty(
            model_info,
            years=config.YEARS_5Y,
            custom_hdd_mean=climate["hdd_mean"],
            custom_hdd_mild=climate["hdd_mild_winter"],
            custom_hdd_cold=climate["hdd_cold_winter"],
        )
        self.assertEqual(len(pred_df), 5)
        self.assertTrue((pred_df["Consumo_m3_Min"] < pred_df["Consumo_m3_Estimado"]).all())
        self.assertTrue((pred_df["Consumo_m3_Max"] > pred_df["Consumo_m3_Estimado"]).all())

    def test_multi_scenario_projections_and_breakeven(self):
        df = load_consumption_data()
        model_info = train_temperature_model(df)
        pred_df = predict_consumption_with_uncertainty(model_info, years=config.YEARS_5Y)

        for sc_key in config.PRICE_SCENARIOS:
            proj_df = simulate_5year_economic_projection(pred_df, scenario_key=sc_key)
            self.assertEqual(len(proj_df), 5)
            self.assertTrue((proj_df["Costo_Min_EUR"] < proj_df["Costo_Total_EUR"]).all())
            self.assertTrue((proj_df["Costo_Max_EUR"] > proj_df["Costo_Total_EUR"]).all())

        sim_worst = simulate_15year_comparison(model_info, scenario_key="peor_caso")
        self.assertEqual(len(sim_worst), 15)
        self.assertAlmostEqual(
            sim_worst.iloc[0]["Acumulado_Solo_Gas"] - sim_worst.iloc[0]["Gasto_Anual_Solo_Gas"],
            config.COSTO_INSTALACION_GAS,
        )
        self.assertAlmostEqual(
            sim_worst.iloc[0]["Acumulado_Hibrido_Con_Sub"] - sim_worst.iloc[0]["Gasto_Anual_Hibrido"],
            config.COSTO_INSTALACION_HIBRIDO_CON_SUB,
        )
        be = find_break_even_point(sim_worst)
        self.assertIsNotNone(be["break_even_year"])
        self.assertGreater(be["net_savings_15y"], 0.0)

        summary = compare_all_scenarios(model_info)
        self.assertEqual(len(summary), len(config.PRICE_SCENARIOS))

    def test_assumptions_consistency_across_languages(self):
        self.assertEqual(config.COSTO_INSTALACION_GAS, 40_000.0)
        self.assertEqual(config.COSTO_INSTALACION_HIBRIDO, 92_500.0)
        self.assertAlmostEqual(config.COSTO_INSTALACION_HIBRIDO_CON_SUB, 64_750.0)

        for lang in SUPPORTED_LANGUAGES:
            intro_text = get_translation(
                "comp_intro",
                lang=lang,
                gas_capex=config.COSTO_INSTALACION_GAS,
                hybrid_capex=config.COSTO_INSTALACION_HIBRIDO,
                subsidy_pct=config.SUBVENCION_HIBRIDO_PCT,
                hybrid_con_sub=config.COSTO_INSTALACION_HIBRIDO_CON_SUB,
            )
            self.assertIn("40,000", intro_text)
            self.assertIn("92,500", intro_text)
            self.assertIn("64,750", intro_text)
            self.assertNotIn("20,000", intro_text)

    def test_notebook_has_no_pip_install(self):
        with open("notebook_gas.ipynb", "r", encoding="utf-8") as fh:
            nb = json.load(fh)
        code_source = "\n".join(
            "".join(cell.get("source", []))
            for cell in nb["cells"]
            if cell.get("cell_type") == "code"
        )
        self.assertNotIn("%pip install", code_source)
        self.assertNotIn("!pip install", code_source)


if __name__ == "__main__":
    unittest.main()
