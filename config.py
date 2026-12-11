"""
config.py - Centralized configuration and modeling assumptions.

All economic, technical, climate, and regulatory assumptions live in this single
module so that application logic, explanatory copy, charts, and notebooks remain
100% consistent.
"""

# ==============================================================================
# 0. REPOSITORY / METADATA
# ==============================================================================
RECOMMENDED_REPO_NAME: str = "gas-to-heatpump-advisor"

# ==============================================================================
# 1. CAPITAL EXPENDITURE (CAPEX) & INSTALLATION COSTS (€)
# ==============================================================================
# Unified single source of truth (resolves prior 40,000 € vs 20,000 € discrepancy):
# - New condensing gas boiler installation: 40,000 €
# - Hybrid heat pump system (air-to-water heat pump + gas peak boiler): 92,500 €
# - German federal subsidy (BEG / KfW) baseline for fossil heating replacement: 30%
COSTO_INSTALACION_GAS: float = 40_000.0
COSTO_INSTALACION_HIBRIDO: float = 92_500.0
SUBVENCION_HIBRIDO_PCT: float = 0.30
COSTO_INSTALACION_HIBRIDO_CON_SUB: float = round(
    COSTO_INSTALACION_HIBRIDO * (1.0 - SUBVENCION_HIBRIDO_PCT), 2
)  # 64,750 €

# ==============================================================================
# 2. TECHNICAL SPECIFICATIONS
# ==============================================================================
# Natural gas volumetric-to-energy conversion factor (~10 kWh per m³)
FACTOR_KWH_POR_M3: float = 10.0

# Hybrid heating operation split:
# Heat pump covers baseline demand (80% of heat); gas covers severe winter peaks (20%)
CUOTA_CALOR_WP: float = 0.80
CUOTA_CALOR_GAS_HIBRIDO: float = 0.20

# Seasonal Coefficient of Performance (JAZ / SCOP) for the air-to-water heat pump
COP_BOMBA_CALOR: float = 3.5

# ==============================================================================
# 3. WEATHER & CLIMATE CONSTANTS (Frankfurt am Main, VDI 2067 / VDI 3807)
# ==============================================================================
FRANKFURT_LATITUDE: float = 50.1109
FRANKFURT_LONGITUDE: float = 8.6821

# Standard German VDI 2067 / VDI 3807 Heating Degree Days (Gradtagzahlen, GTZ 20/15):
# Indoor target temperature = 20.0 °C, Heating limit (Heizgrenztemperatur) = 15.0 °C
HEATING_BASE_TEMP: float = 20.0
HEATING_LIMIT_TEMP: float = 15.0

# Fallback 11-year Frankfurt am Main HDD climatology (used if Open-Meteo API is offline)
HDD_MEAN: float = 3035.3
HDD_STD: float = 290.1
HDD_MILD_WINTER: float = 2773.1  # ~P10 mild winter in Frankfurt
HDD_COLD_WINTER: float = 3359.3  # ~P90 harsh winter in Frankfurt

# ==============================================================================
# 4. ENERGY PRICE SCENARIOS (2027 - 2041, 15 years)
# ==============================================================================
# Under EU ETS-2 starting 2027/2028, CO2 allowance prices directly affect natural gas.
# Gas trajectories are expressed in €/m³ (multiply €/kWh by FACTOR_KWH_POR_M3 = 10).
PRICE_SCENARIOS = {
    "peor_caso": {
        "id": "peor_caso",
        "name_es": "Peor Escenario (Crisis ETS-2)",
        "name_en": "Worst-Case Scenario (ETS-2 Shock)",
        "name_de": "Worst-Case-Szenario (ETS-2-Schock)",
        "desc_es": (
            "Fuerte encarecimiento del CO₂ en subastas libres ETS-2. "
            "El gas escala de 14 a 24 ct/kWh (1,40 – 2,40 €/m³); electricidad a 32 ct/kWh."
        ),
        "desc_en": (
            "Severe CO₂ price surge under open ETS-2 auctions. "
            "Gas rises from 14 to 24 ct/kWh (€1.40 – €2.40/m³); electricity at 32 ct/kWh."
        ),
        "desc_de": (
            "Starker CO₂-Preisanstieg im freien ETS-2-Handel. "
            "Gas steigt von 14 auf 24 ct/kWh (1,40 – 2,40 €/m³); Strom bei 32 ct/kWh."
        ),
        "gas_m3": [1.40, 1.60, 1.80, 2.00, 2.20, 2.30, 2.40, 2.40, 2.40, 2.40, 2.40, 2.40, 2.40, 2.40, 2.40],
        "elec_kwh": 0.32,
    },
    "moderado": {
        "id": "moderado",
        "name_es": "Escenario Base / Moderado",
        "name_en": "Baseline / Moderate Scenario",
        "name_de": "Basisszenario / Moderat",
        "desc_es": (
            "Transición ordenada con precios moderados de CO₂. "
            "El gas sube de 12 a 17 ct/kWh (1,20 – 1,70 €/m³); electricidad a 30 ct/kWh."
        ),
        "desc_en": (
            "Orderly transition with moderate CO₂ pricing. "
            "Gas rises from 12 to 17 ct/kWh (€1.20 – €1.70/m³); electricity at 30 ct/kWh."
        ),
        "desc_de": (
            "Geordnete Transformation mit moderaten CO₂-Preisen. "
            "Gas steigt von 12 auf 17 ct/kWh (1,20 – 1,70 €/m³); Strom bei 30 ct/kWh."
        ),
        "gas_m3": [1.20, 1.30, 1.40, 1.50, 1.60, 1.65, 1.70, 1.70, 1.70, 1.70, 1.70, 1.70, 1.70, 1.70, 1.70],
        "elec_kwh": 0.30,
    },
    "transicion_verde": {
        "id": "transicion_verde",
        "name_es": "Transición Renovable Rápida",
        "name_en": "Fast Renewable Transition",
        "name_de": "Schnelle Erneuerbaren-Wende",
        "desc_es": (
            "Gas penalizado hasta 20 ct/kWh (2,00 €/m³) combinado con "
            "electricidad renovable más barata (24 ct/kWh)."
        ),
        "desc_en": (
            "Higher fossil gas pricing (up to 20 ct/kWh / €2.00/m³) paired with "
            "cheaper renewable electricity (24 ct/kWh)."
        ),
        "desc_de": (
            "Höhere Gaspreise (bis 20 ct/kWh / 2,00 €/m³) kombiniert mit "
            "günstigerem Grünstrom (24 ct/kWh)."
        ),
        "gas_m3": [1.30, 1.45, 1.60, 1.75, 1.90, 2.00, 2.00, 2.00, 2.00, 2.00, 2.00, 2.00, 2.00, 2.00, 2.00],
        "elec_kwh": 0.24,
    },
    "gas_estable": {
        "id": "gas_estable",
        "name_es": "Escenario Conservador (Gas Estable)",
        "name_en": "Conservative Scenario (Stable Gas)",
        "name_de": "Konservatives Szenario (Stabiles Gas)",
        "desc_es": (
            "Impacto limitado del ETS-2 con precios contenidos del gas "
            "(11 a 13,5 ct/kWh) y electricidad estable a 30 ct/kWh."
        ),
        "desc_en": (
            "Limited ETS-2 impact with contained gas prices "
            "(11 to 13.5 ct/kWh) and stable electricity at 30 ct/kWh."
        ),
        "desc_de": (
            "Begrenzter ETS-2-Effekt mit moderaten Gaspreisen "
            "(11 bis 13,5 ct/kWh) und stabilem Strompreis von 30 ct/kWh."
        ),
        "gas_m3": [1.10, 1.15, 1.20, 1.25, 1.30, 1.35, 1.35, 1.35, 1.35, 1.35, 1.35, 1.35, 1.35, 1.35, 1.35],
        "elec_kwh": 0.30,
    },
}

# ==============================================================================
# 5. FORECAST HORIZONS
# ==============================================================================
YEARS_5Y = [2027, 2028, 2029, 2030, 2031]
YEARS_15Y = list(range(2027, 2042))  # 2027 to 2041 (15 years)
