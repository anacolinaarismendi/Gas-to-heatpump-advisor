"""
translations.py - Multi-language localization dictionary and helper functions.

Supports:
- Español (Spanish)
- English (English)
- Deutsch (German)
"""

from typing import Any, Dict

SUPPORTED_LANGUAGES = ["Español", "English", "Deutsch"]

LANG_CODES = {
    "Español": "es",
    "English": "en",
    "Deutsch": "de",
}

translations: Dict[str, Dict[str, str]] = {
    "page_title": {
        "Español": "Predicción de Gas y Retorno Híbrido (Frankfurt)",
        "English": "Gas Prediction & Hybrid Heating ROI (Frankfurt)",
        "Deutsch": "Gasprognose & Hybrid-Heizungs-ROI (Frankfurt)",
    },
    "title": {
        "Español": "🔥 Predicción de Consumo de Gas y Comparativa de Sistemas de Calefacción",
        "English": "🔥 Gas Consumption Prediction & Heating System Comparison",
        "Deutsch": "🔥 Gasverbrauchsprognose & Heizsystemvergleich",
    },
    "intro": {
        "Español": (
            "Esta aplicación modela el consumo de gas a partir de la temperatura exterior "
            "(**Grados-Día de Calefacción de Frankfurt am Main** vía Open-Meteo / VDI 2067) "
            "usando **Regresión Lineal**. Proyecta el consumo con **bandas de incertidumbre**, "
            "evalúa varios escenarios de precio de gas y CO₂ (**ETS-2**) y compara el coste total "
            "a 15 años frente a un **Sistema Híbrido** (Bomba de calor + Gas)."
        ),
        "English": (
            "This application models gas demand from outdoor temperature "
            "(**Frankfurt am Main Heating Degree Days** via Open-Meteo / VDI 2067) "
            "using **Linear Regression**. It forecasts demand with **uncertainty bands**, "
            "evaluates multiple gas and CO₂ price scenarios (**ETS-2**), and compares 15-year "
            "lifecycle costs against a **Hybrid System** (Heat Pump + Gas)."
        ),
        "Deutsch": (
            "Diese Anwendung modelliert den Gasverbrauch anhand der Außentemperatur "
            "(**Frankfurter Heizgradtage** über Open-Meteo / VDI 2067) mittels **linearer Regression**. "
            "Sie prognostiziert den Bedarf mit **Unsicherheitsbändern**, vergleicht mehrere Gas- und "
            "CO₂-Preisszenarien (**ETS-2**) und berechnet die 15-Jahres-Gesamtkosten im Vergleich "
            "zu einem **Hybridsystem** (Wärmepumpe + Gas)."
        ),
    },
    "lang_selector": {
        "Español": "Idioma / Language / Sprache",
        "English": "Language / Idioma / Sprache",
        "Deutsch": "Sprache / Language / Idioma",
    },
    "sidebar_settings": {
        "Español": "⚙️ Configuración y Escenarios",
        "English": "⚙️ Settings & Scenarios",
        "Deutsch": "⚙️ Einstellungen & Szenarien",
    },
    "scenario_label": {
        "Español": "📈 Escenario de Precios (ETS-2)",
        "English": "📈 Price Scenario (ETS-2)",
        "Deutsch": "📈 Preisszenario (ETS-2)",
    },
    "custom_scenario_name": {
        "Español": "🛠️ Personalizado",
        "English": "🛠️ Custom",
        "Deutsch": "🛠️ Benutzerdefiniert",
    },
    "custom_params_title": {
        "Español": "Parámetros Personalizados",
        "English": "Custom Parameters",
        "Deutsch": "Benutzerdefinierte Parameter",
    },
    "slider_gas_start": {
        "Español": "Gas en 2027 (€/m³)",
        "English": "Gas in 2027 (€/m³)",
        "Deutsch": "Gas 2027 (€/m³)",
    },
    "slider_gas_end": {
        "Español": "Gas 2031–2041 (€/m³)",
        "English": "Gas 2031–2041 (€/m³)",
        "Deutsch": "Gas 2031–2041 (€/m³)",
    },
    "slider_elec": {
        "Español": "Electricidad (€/kWh)",
        "English": "Electricity (€/kWh)",
        "Deutsch": "Strompreis (€/kWh)",
    },
    "slider_subsidy": {
        "Español": "Subvención Híbrido (BEG/KfW)",
        "English": "Hybrid Subsidy (BEG/KfW)",
        "Deutsch": "Hybrid-Förderung (BEG/KfW)",
    },
    "assumptions_title": {
        "Español": "📋 Supuestos Centralizados (config.py)",
        "English": "📋 Centralized Assumptions (config.py)",
        "Deutsch": "📋 Zentrale Annahmen (config.py)",
    },
    "assumptions_body": {
        "Español": (
            "- **Instalación Gas:** {gas_capex:,.0f} €\n"
            "- **Instalación Híbrido (bruto):** {hybrid_capex:,.0f} €\n"
            "- **Subvención aplicada:** {subsidy_pct:.0%} (**{hybrid_net:,.0f} €** neto)\n"
            "- **COP Bomba de Calor (JAZ):** {cop:.1f}\n"
            "- **Reparto térmico:** {wp_share:.0%} Bomba / {gas_share:.0%} Gas\n"
            "- **Climatología Frankfurt:** {hdd_mean:,.0f} HDD (P10: {hdd_mild:,.0f} · P90: {hdd_cold:,.0f})"
        ),
        "English": (
            "- **Gas Installation:** €{gas_capex:,.0f}\n"
            "- **Hybrid Installation (gross):** €{hybrid_capex:,.0f}\n"
            "- **Applied Subsidy:** {subsidy_pct:.0%} (**€{hybrid_net:,.0f}** net)\n"
            "- **Heat Pump COP (SCOP):** {cop:.1f}\n"
            "- **Heat Split:** {wp_share:.0%} Heat Pump / {gas_share:.0%} Gas\n"
            "- **Frankfurt Climatology:** {hdd_mean:,.0f} HDD (P10: {hdd_mild:,.0f} · P90: {hdd_cold:,.0f})"
        ),
        "Deutsch": (
            "- **Gasinstallation:** {gas_capex:,.0f} €\n"
            "- **Hybridinstallation (brutto):** {hybrid_capex:,.0f} €\n"
            "- **Förderung:** {subsidy_pct:.0%} (**{hybrid_net:,.0f} €** netto)\n"
            "- **Wärmepumpen-JAZ (SCOP):** {cop:.1f}\n"
            "- **Wärmeanteil:** {wp_share:.0%} WP / {gas_share:.0%} Gas\n"
            "- **Klima Frankfurt:** {hdd_mean:,.0f} HGT (P10: {hdd_mild:,.0f} · P90: {hdd_cold:,.0f})"
        ),
    },
    "weather_live": {
        "Español": "🌤️ Datos meteorológicos en vivo: Open-Meteo (Frankfurt am Main, VDI 2067)",
        "English": "🌤️ Live weather data: Open-Meteo (Frankfurt am Main, VDI 2067)",
        "Deutsch": "🌤️ Live-Wetterdaten: Open-Meteo (Frankfurt am Main, VDI 2067)",
    },
    "weather_cached": {
        "Español": "📦 Datos meteorológicos locales (caché Open-Meteo Frankfurt am Main, VDI 2067)",
        "English": "📦 Bundled weather data (Open-Meteo Frankfurt am Main cache, VDI 2067)",
        "Deutsch": "📦 Lokale Wetterdaten (Open-Meteo-Cache Frankfurt am Main, VDI 2067)",
    },
    "sec1": {
        "Español": "1. Datos Históricos y Sensibilidad Térmica",
        "English": "1. Historical Data & Thermal Sensitivity",
        "Deutsch": "1. Historische Daten & Thermische Sensitivität",
    },
    "chart1": {
        "Español": "Consumo Histórico vs. Grados-Día de Calefacción (Frankfurt)",
        "English": "Historical Consumption vs. Heating Degree Days (Frankfurt)",
        "Deutsch": "Historischer Verbrauch vs. Heizgradtage (Frankfurt)",
    },
    "chart1_sub": {
        "Español": "Consumo Anual de Gas Registrado (m³)",
        "English": "Recorded Annual Gas Consumption (m³)",
        "Deutsch": "Erfasster jährlicher Gasverbrauch (m³)",
    },
    "hdd_axis": {
        "Español": "Grados-Día de Calefacción / HDD (Frankfurt)",
        "English": "Heating Degree Days / HDD (Frankfurt)",
        "Deutsch": "Heizgradtage / HGT (Frankfurt)",
    },
    "consumption_axis": {
        "Español": "Consumo de Gas (m³)",
        "English": "Gas Consumption (m³)",
        "Deutsch": "Gasverbrauch (m³)",
    },
    "observed_label": {
        "Español": "Consumo Observado",
        "English": "Observed Consumption",
        "Deutsch": "Beobachteter Verbrauch",
    },
    "regression_line_label": {
        "Español": "Regresión Lineal (α·HDD + β)",
        "English": "Linear Regression (α·HDD + β)",
        "Deutsch": "Lineare Regression (α·HGT + β)",
    },
    "pred_band_label": {
        "Español": "Banda de Predicción (~90%)",
        "English": "Prediction Band (~90%)",
        "Deutsch": "Prognoseband (~90 %)",
    },
    "hdd_expl": {
        "Español": (
            "💡 **¿Por qué modelar con Grados-Día (HDD) y no con el año civil?**\n"
            "Correlacionar el consumo con el año asume una tendencia artificial (por ejemplo, que el ahorro "
            "puntual de 2022–2023 caiga hacia cero indefinidamente). Los **Grados-Día de Calefacción (HDD)** "
            "de Frankfurt (estándar alemán VDI 2067, base 20 °C / límite 15 °C) capturan la demanda física real según el frío exterior."
        ),
        "English": (
            "💡 **Why model with Heating Degree Days (HDD) instead of calendar year?**\n"
            "Regressing consumption on the calendar year assumes an artificial time trend (e.g. projecting that "
            "2022–2023 emergency savings fall toward zero forever). Frankfurt **Heating Degree Days (HDD)** "
            "(German VDI 2067 standard, 20 °C base / 15 °C threshold) capture the real physical heat demand driven by outdoor cold."
        ),
        "Deutsch": (
            "💡 **Warum mit Heizgradtagen (HGT) statt mit dem Kalenderjahr modellieren?**\n"
            "Eine Regression über das Jahr unterstellt einen künstlichen Trend (z. B. dass Einsparungen aus 2022–2023 "
            "endlos gegen Null fallen). Frankfurter **Heizgradtage (HGT)** nach VDI 2067 (20 °C Innen / 15 °C Heizgrenze) "
            "bilden den realen physikalischen Wärmebedarf ab."
        ),
    },
    "sec2": {
        "Español": "2. Modelo Físico de Machine Learning (Regresión Lineal)",
        "English": "2. Physical Machine Learning Model (Linear Regression)",
        "Deutsch": "2. Physikalisches Machine-Learning-Modell (Lineare Regression)",
    },
    "training": {
        "Español": "Modelo `LinearRegression` entrenado sobre los Grados-Día de Calefacción de Frankfurt.",
        "English": "`LinearRegression` model trained on Frankfurt Heating Degree Days.",
        "Deutsch": "`LinearRegression`-Modell trainiert auf Frankfurter Heizgradtagen.",
    },
    "success": {
        "Español": "¡Modelo físico entrenado con éxito!",
        "English": "Physical model trained successfully!",
        "Deutsch": "Physikalisches Modell erfolgreich trainiert!",
    },
    "alpha_metric": {
        "Español": "Sensibilidad Térmica (α)",
        "English": "Thermal Sensitivity (α)",
        "Deutsch": "Thermische Sensitivität (α)",
    },
    "alpha_desc": {
        "Español": "m³ de gas demandados por cada Grado-Día de frío.",
        "English": "m³ of gas demanded per heating degree-day.",
        "Deutsch": "m³ Gasbedarf pro zusätzlichem Heizgradtag.",
    },
    "beta_metric": {
        "Español": "Carga Base Constante (β)",
        "English": "Constant Base Load (β)",
        "Deutsch": "Konstante Grundlast (β)",
    },
    "beta_desc": {
        "Español": "m³ anuales para Agua Caliente Sanitaria (Warmwasser) y pérdidas fijas.",
        "English": "Annual m³ for domestic hot water (Warmwasser) and fixed losses.",
        "Deutsch": "Jährlicher m³-Bedarf für Warmwasser und Grundverluste.",
    },
    "r2_metric": {
        "Español": "Calidad de Ajuste (R²)",
        "English": "Goodness of Fit (R²)",
        "Deutsch": "Bestimmtheitsmaß (R²)",
    },
    "r2_desc": {
        "Español": "Ajuste lineal sobre {n_samples} periodos históricos de lectura.",
        "English": "Linear fit across {n_samples} historical billing periods.",
        "Deutsch": "Linearer Fit über {n_samples} historische Abrechnungsperioden.",
    },
    "why_linear_title": {
        "Español": "🧠 ¿Por qué Regresión Lineal y no Random Forest?",
        "English": "🧠 Why Linear Regression instead of Random Forest?",
        "Deutsch": "🧠 Warum Lineare Regression statt Random Forest?",
    },
    "why_linear_body": {
        "Español": (
            "Los árboles de decisión y **Random Forest** dividen los datos en hojas y predicen promedios locales: "
            "**no pueden extrapolar** fuera del rango histórico (en un invierno extremo o año futuro devuelven una línea plana). "
            "La **Regresión Lineal** sobre Grados-Día (`Consumo = α·HDD + β`) respeta la física de transferencia de calor "
            "y extrapola de forma coherente e interpretable."
        ),
        "English": (
            "Decision trees and **Random Forest** partition data into leaves and output local averages: "
            "**they cannot extrapolate** beyond the observed training range (producing a flat cap in extreme winters or future years). "
            "**Linear Regression** on Heating Degree Days (`Consumption = α·HDD + β`) reflects heat-loss physics "
            "and extrapolates transparently."
        ),
        "Deutsch": (
            "Entscheidungsbäume und **Random Forest** teilen Daten in Blätter und liefern lokale Mittelwerte: "
            "**sie können nicht extrapolieren** außerhalb des Trainingsbereichs. Die **Lineare Regression** auf "
            "Heizgradtage (`Verbrauch = α·HGT + β`) bildet die Wärmeverlustphysik ab und extrapoliert konsistent."
        ),
    },
    "sec3": {
        "Español": "3. Predicción a 5 Años con Rango de Incertidumbre (2027 – 2031)",
        "English": "3. 5-Year Forecast with Uncertainty Range (2027 – 2031)",
        "Deutsch": "3. 5-Jahres-Prognose mit Unsicherheitsbereich (2027 – 2031)",
    },
    "uncertainty_intro": {
        "Español": (
            "El consumo futuro no es una línea única: varía con la dureza del invierno y el error residual del modelo. "
            "Mostramos el **consumo esperado** (~{hdd_mean:,.0f} HDD) junto a la banda entre un **invierno templado (P10: {hdd_mild:,.0f} HDD)** "
            "y un **invierno severo (P90: {hdd_cold:,.0f} HDD)**."
        ),
        "English": (
            "Future demand is not a single line: it varies with winter severity and model residual error. "
            "We show **expected demand** (~{hdd_mean:,.0f} HDD) flanked by the uncertainty band between a "
            "**mild winter (P10: {hdd_mild:,.0f} HDD)** and a **harsh winter (P90: {hdd_cold:,.0f} HDD)**."
        ),
        "Deutsch": (
            "Der künftige Verbrauch ist keine einzelne Linie: Er schwankt mit der Winterhärte und dem Modellfehler. "
            "Dargestellt werden der **erwartete Verbrauch** (~{hdd_mean:,.0f} HGT) sowie das Band zwischen einem "
            "**milden Winter (P10: {hdd_mild:,.0f} HGT)** und einem **strengen Winter (P90: {hdd_cold:,.0f} HGT)**."
        ),
    },
    "chart2": {
        "Español": "Proyección de Consumo de Gas con Rango de Incertidumbre (m³)",
        "English": "Gas Consumption Projection with Uncertainty Band (m³)",
        "Deutsch": "Gasverbrauchsprognose mit Unsicherheitsband (m³)",
    },
    "typical_label": {
        "Español": "Invierno Promedio (Esperado)",
        "English": "Typical Winter (Expected)",
        "Deutsch": "Normaler Winter (Erwartet)",
    },
    "mild_label": {
        "Español": "Invierno Templado (P10)",
        "English": "Mild Winter (P10)",
        "Deutsch": "Milder Winter (P10)",
    },
    "cold_label": {
        "Español": "Invierno Severo (P90)",
        "English": "Harsh Winter (P90)",
        "Deutsch": "Strenger Winter (P90)",
    },
    "range_band_label": {
        "Español": "Rango [{mild} – {cold}]",
        "English": "Range [{mild} – {cold}]",
        "Deutsch": "Bandbreite [{mild} – {cold}]",
    },
    "sec4": {
        "Español": "4. Proyección Económica y Escenario Seleccionado (5 Años)",
        "English": "4. Economic Projection & Selected Scenario (5 Years)",
        "Deutsch": "4. Wirtschaftliche Prognose & Gewähltes Szenario (5 Jahre)",
    },
    "ets2_note": {
        "Español": (
            "**Impacto del Régimen de Emisiones Europeo (ETS-2):** "
            "A partir de 2027/2028 entra en vigor el ETS-2 para edificios residenciales y transporte en la UE. "
            "Usa el selector lateral para contrastar desde un escenario conservador hasta un shock de precios del CO₂."
        ),
        "English": (
            "**Impact of the European Emissions Trading System (ETS-2):** "
            "Starting in 2027/2028, EU ETS-2 covers residential heating and transport. "
            "Use the sidebar selector to test scenarios ranging from stable gas prices to a CO₂ price shock."
        ),
        "Deutsch": (
            "**Auswirkungen des europäischen Emissionshandels (ETS-2):** "
            "Ab 2027/2028 greift das EU-ETS-2 für Gebäude und Verkehr. "
            "Nutzen Sie die Seitenleiste, um Szenarien von stabilen Gaspreisen bis zum CO₂-Preisschock zu vergleichen."
        ),
    },
    "table_proj": {
        "Español": "Tabla de Proyección Anual con Rango",
        "English": "Annual Projection Table with Uncertainty",
        "Deutsch": "Jährliche Prognosetabelle mit Bandbreite",
    },
    "col_min_m3": {
        "Español": "Mín. m³",
        "English": "Min m³",
        "Deutsch": "Min. m³",
    },
    "col_exp_m3": {
        "Español": "Esperado m³",
        "English": "Expected m³",
        "Deutsch": "Erwartet m³",
    },
    "col_max_m3": {
        "Español": "Máx. m³",
        "English": "Max m³",
        "Deutsch": "Max. m³",
    },
    "col_price_m3": {
        "Español": "Precio €/m³",
        "English": "Price €/m³",
        "Deutsch": "Preis €/m³",
    },
    "col_min_eur": {
        "Español": "Mín. €",
        "English": "Min €",
        "Deutsch": "Min. €",
    },
    "col_exp_eur": {
        "Español": "Esperado €",
        "English": "Expected €",
        "Deutsch": "Erwartet €",
    },
    "col_max_eur": {
        "Español": "Máx. €",
        "English": "Max €",
        "Deutsch": "Max. €",
    },
    "summary": {
        "Español": "Resumen Económico (2027 – 2031)",
        "English": "Economic Summary (2027 – 2031)",
        "Deutsch": "Wirtschaftliche Zusammenfassung (2027 – 2031)",
    },
    "total_spend": {
        "Español": "Gasto Acumulado en Facturas (5 años)",
        "English": "5-Year Cumulative Gas Bills",
        "Deutsch": "Kumulierte 5-Jahres-Gaskosten",
    },
    "range_delta": {
        "Español": "Rango: {low:,.0f} € – {high:,.0f} €",
        "English": "Range: €{low:,.0f} – €{high:,.0f}",
        "Deutsch": "Bandbreite: {low:,.0f} € – {high:,.0f} €",
    },
    "annual_cost": {
        "Español": "Factura Estimada en 2031",
        "English": "Estimated 2031 Annual Bill",
        "Deutsch": "Geschätzte Jahresrechnung 2031",
    },
    "cold_winter_delta": {
        "Español": "Invierno severo: {high:,.0f} €",
        "English": "Harsh winter: €{high:,.0f}",
        "Deutsch": "Strenger Winter: {high:,.0f} €",
    },
    "monthly_warn": {
        "Español": "En un invierno frío bajo este escenario, la factura de 2031 superaría los **{monthly_cost:,.0f} €/mes** ({annual_cost:,.0f} €/año).",
        "English": "In a harsh winter under this scenario, the 2031 gas bill would exceed **€{monthly_cost:,.0f}/month** (€{annual_cost:,.0f}/year).",
        "Deutsch": "In einem strengen Winter übersteigt die Gasrechnung 2031 **{monthly_cost:,.0f} €/Monat** ({annual_cost:,.0f} €/Jahr).",
    },
    "chart3": {
        "Español": "Proyección de Coste Anual de Gas con Banda de Incertidumbre (€)",
        "English": "Annual Gas Cost Forecast with Uncertainty Band (€)",
        "Deutsch": "Jährliche Gaskostenprognose mit Unsicherheitsband (€)",
    },
    "expected_cost_label": {
        "Español": "Coste Esperado (€)",
        "English": "Expected Cost (€)",
        "Deutsch": "Erwartete Kosten (€)",
    },
    "annual_spend_axis": {
        "Español": "Gasto Anual (€)",
        "English": "Annual Cost (€)",
        "Deutsch": "Jährliche Kosten (€)",
    },
    "sec5": {
        "Español": "🏗️ 5. Comparativa de Inversión y Retorno (15 Años): Solo Gas vs. Sistema Híbrido",
        "English": "🏗️ 5. 15-Year Investment & Break-Even Comparison: Gas Only vs. Hybrid System",
        "Deutsch": "🏗️ 5. 15-Jahres-Investitions- & Amortisationsvergleich: Nur Gas vs. Hybridsystem",
    },
    "comp_intro": {
        "Español": (
            "Se comparan los costes totales acumulados (inversión inicial + facturas durante **15 años**) "
            "entre una caldera nueva de gas (**{gas_capex:,.0f} €**) y un sistema híbrido aerotérmico "
            "(**{hybrid_capex:,.0f} €** brutas, o **{hybrid_con_sub:,.0f} €** netas tras **{subsidy_pct:.0%}** de subvención)."
        ),
        "English": (
            "Cumulative lifecycle costs (initial Capex + energy bills over **15 years**) are compared "
            "between a new gas boiler (**€{gas_capex:,.0f}**) and an air-to-water hybrid system "
            "(**€{hybrid_capex:,.0f}** gross, or **€{hybrid_con_sub:,.0f}** net after a **{subsidy_pct:.0%}** grant)."
        ),
        "Deutsch": (
            "Vergleich der kumulierten Gesamtkosten (Anfangsinvestition + Energierechnungen über **15 Jahre**) "
            "zwischen einer neuen Gastherme (**{gas_capex:,.0f} €**) und einem Hybrid-Wärmepumpensystem "
            "(**{hybrid_capex:,.0f} €** brutto bzw. **{hybrid_con_sub:,.0f} €** netto nach **{subsidy_pct:.0%}** Förderung)."
        ),
    },
    "opt1": {
        "Español": "Opción 1: Solo Gas (Instalación {gas_capex_k:.0f}k €)",
        "English": "Option 1: Gas Only (Install €{gas_capex_k:.0f}k)",
        "Deutsch": "Option 1: Nur Gas (Installation {gas_capex_k:.0f}k €)",
    },
    "opt2_no": {
        "Español": "Opción 2: Híbrido SIN Subvención (Instalación {hybrid_capex_k:.1f}k €)",
        "English": "Option 2: Hybrid NO Subsidy (Install €{hybrid_capex_k:.1f}k)",
        "Deutsch": "Option 2: Hybrid OHNE Förderung (Installation {hybrid_capex_k:.1f}k €)",
    },
    "opt2_yes": {
        "Español": "Opción 3: Híbrido CON Subvención {subsidy_pct:.0%} (Instalación {hybrid_con_sub_k:.1f}k €)",
        "English": "Option 3: Hybrid WITH {subsidy_pct:.0%} Subsidy (Install €{hybrid_con_sub_k:.1f}k)",
        "Deutsch": "Option 3: Hybrid MIT {subsidy_pct:.0%} Förderung (Installation {hybrid_con_sub_k:.1f}k €)",
    },
    "chart4": {
        "Español": "Punto de Equilibrio (Break-Even): Coste Acumulado con Incertidumbre",
        "English": "Break-Even Analysis: Cumulative Cost with Uncertainty",
        "Deutsch": "Break-Even-Analyse: Kumulierte Kosten mit Unsicherheitsband",
    },
    "x_axis": {
        "Español": "Año",
        "English": "Year",
        "Deutsch": "Jahr",
    },
    "y_axis": {
        "Español": "Coste Acumulado (€)",
        "English": "Cumulative Cost (€)",
        "Deutsch": "Kumulierte Kosten (€)",
    },
    "conc_title": {
        "Español": "Conclusiones del Escenario Seleccionado:",
        "English": "Selected Scenario Conclusions:",
        "Deutsch": "Schlussfolgerungen für das gewählte Szenario:",
    },
    "conc_1": {
        "Español": "• La **Bomba de Calor Híbrida con subvención ({subsidy_pct:.0%})** amortiza su mayor inversión inicial y cruza la curva de solo gas en **{break_even_year}** (año {years_from_start} de operación).",
        "English": "• The **Subsidized Hybrid Heat Pump ({subsidy_pct:.0%})** recovers its higher upfront Capex and crosses the gas curve in **{break_even_year}** (year {years_from_start} of operation).",
        "Deutsch": "• Die **geförderte Hybrid-Wärmepumpe ({subsidy_pct:.0%})** amortisiert die höhere Anfangsinvestition und kreuzt die Gaskurve im Jahr **{break_even_year}** (Betriebsjahr {years_from_start}).",
    },
    "conc_2": {
        "Español": "• Al final del horizonte de 15 años, el ahorro neto acumulado frente a solo gas alcanza **{net_savings:,.0f} €**.",
        "English": "• Over the 15-year horizon, cumulative net savings compared to gas only reach **€{net_savings:,.0f}**.",
        "Deutsch": "• Über den 15-Jahres-Horizont belaufen sich die kumulierten Nettoeinsparungen gegenüber Nur-Gas auf **{net_savings:,.0f} €**.",
    },
    "conc_no_breakeven": {
        "Español": "• Bajo este escenario y nivel de subvención, el punto de equilibrio supera los 15 años (diferencia neta a 15 años: {net_savings:,.0f} €).",
        "English": "• Under this price scenario and subsidy level, break-even extends beyond 15 years (15-year net difference: €{net_savings:,.0f}).",
        "Deutsch": "• In diesem Preisszenario und bei dieser Förderhöhe liegt der Break-Even jenseits von 15 Jahren (15-Jahres-Nettodifferenz: {net_savings:,.0f} €).",
    },
    "multi_scenario_title": {
        "Español": "📊 Comparativa Multi-Escenario (Gas vs. Híbrido a 15 Años)",
        "English": "📊 Multi-Scenario Comparison (15-Year Gas vs. Hybrid)",
        "Deutsch": "📊 Multi-Szenario-Vergleich (15 Jahre Gas vs. Hybrid)",
    },
    "col_scenario": {
        "Español": "Escenario",
        "English": "Scenario",
        "Deutsch": "Szenario",
    },
    "col_gas_traj": {
        "Español": "Gas (ct/kWh)",
        "English": "Gas (ct/kWh)",
        "Deutsch": "Gas (ct/kWh)",
    },
    "col_elec_ct": {
        "Español": "Elec. (ct/kWh)",
        "English": "Elec. (ct/kWh)",
        "Deutsch": "Strom (ct/kWh)",
    },
    "col_gas_15y": {
        "Español": "Solo Gas 15a (€)",
        "English": "Gas Only 15y (€)",
        "Deutsch": "Nur Gas 15J (€)",
    },
    "col_hib_sub_15y": {
        "Español": "Híbrido c/Subv. 15a (€)",
        "English": "Hybrid w/Grant 15y (€)",
        "Deutsch": "Hybrid m/Förd. 15J (€)",
    },
    "col_be_sub": {
        "Español": "Break-Even c/Subv.",
        "English": "Break-Even w/Grant",
        "Deutsch": "Break-Even m/Förd.",
    },
    "col_be_nosub": {
        "Español": "Break-Even s/Subv.",
        "English": "Break-Even no Grant",
        "Deutsch": "Break-Even o/Förd.",
    },
    "col_savings_15y": {
        "Español": "Ahorro Neto 15a (€)",
        "English": "15y Net Savings (€)",
        "Deutsch": "Nettoersparnis 15J (€)",
    },
    "beyond_15y": {
        "Español": "> 15 años",
        "English": "> 15 years",
        "Deutsch": "> 15 Jahre",
    },
}


def get_translation(key: str, lang: str = "Español", **kwargs: Any) -> str:
    """
    Retrieve localized string and format dynamically with provided keyword arguments.
    """
    if key not in translations:
        return key
    lang_dict = translations[key]
    text = lang_dict.get(lang, lang_dict.get("Español", key))
    if kwargs:
        try:
            return text.format(**kwargs)
        except Exception:
            return text
    return text
