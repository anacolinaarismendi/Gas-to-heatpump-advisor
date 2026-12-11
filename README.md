# 🔥 Gas-to-HeatPump Advisor (Frankfurt Heating Transition ROI)

### *Modelado Físico del Consumo de Gas con Grados-Día (Frankfurt), Incertidumbre y Comparativa Multi-Escenario (ETS-2)*

[![Streamlit App](https://static.streamlit.io/badges/streamlit_badge_black_white.svg)](https://gas-to-heatpump-advisor-hea.streamlit.app)
[![Python 3.10+](https://img.shields.io/badge/python-3.10+-blue.svg)](https://www.python.org/downloads/)

> 🌐 **Aplicación desplegada en vivo:** [https://gas-to-heatpump-advisor-hea.streamlit.app](https://gas-to-heatpump-advisor-hea.streamlit.app)

Esta aplicación interactiva en **Streamlit** modela el consumo de gas natural de un edificio residencial en **Frankfurt am Main** a partir de la temperatura exterior (**Grados-Día de Calefacción / HDD**, estándar alemán VDI 2067 con datos de **Open-Meteo / DWD**), cuantifica la **incertidumbre meteorológica y del modelo**, y compara el coste total acumulado a 15 años entre mantener una caldera de gas nueva o instalar un **Sistema Híbrido** (Bomba de calor + Gas) bajo múltiples escenarios de precios y carbono (**EU ETS-2**).

---

## 🌟 Características Principales

1. **Modelización Física con Temperatura (Grados-Día de Frankfurt):**
   - Consulta en vivo la API histórica de **Open-Meteo** (respaldada por reanálisis ERA5 / DWD) para Frankfurt am Main (`50.1109° N, 8.6821° E`), con respaldo local en `data/historical_consumption.csv` si no hay conexión.
   - Aplica la metodología alemana **VDI 2067 / VDI 3807** (base interior 20 °C, umbral de calefacción 15 °C) para separar la sensibilidad térmica del edificio ($\alpha$, en $\text{m}^3/\text{HDD}$) de la carga base independiente del clima ($\beta$, agua caliente sanitaria y pérdidas fijas).

2. **Rango de Incertidumbre (No una sola línea):**
   - Tanto la regresión histórica como las proyecciones de consumo (5 años) y de costes acumulados (5 y 15 años) muestran **bandas sombreadas de incertidumbre** que combinan variabilidad climática (**invierno templado P10** vs. **invierno severo P90**) y el error residual del ajuste.

3. **Comparativa Gas vs. Híbrido con Múltiples Escenarios de Precio:**
   - **Peor Escenario (Crisis ETS-2):** gas de 14 a 24 ct/kWh, electricidad 32 ct/kWh.
   - **Escenario Base / Moderado:** gas de 12 a 17 ct/kWh, electricidad 30 ct/kWh.
   - **Transición Renovable Rápida:** gas hasta 20 ct/kWh, electricidad limpia a 24 ct/kWh.
   - **Escenario Conservador (Gas Estable):** gas de 11 a 13,5 ct/kWh, electricidad 30 ct/kWh.
   - **Personalizado:** controles deslizantes para precios y porcentaje de subvención BEG/KfW, más una **tabla resumen multi-escenario** lado a lado.

4. **Todos los Supuestos Centralizados en `config.py`:**
   - Inversión de nueva caldera de gas (**40.000 €** — unificando la discrepancia previa entre código y texto), sistema híbrido (**92.500 €** bruto / **64.750 €** con 30 % de subvención), COP 3,5, reparto 80 % bomba / 20 % gas y parámetros climáticos viven en un único archivo.

5. **Código Modular y Traducciones Independientes:**
   - `config.py` (supuestos), `weather.py` (Open-Meteo HDD), `calculations.py` (funciones puras de ML y finanzas), `translations.py` (Español, English, Deutsch) y `app.py` (UI de Streamlit).

---

## 🧠 ¿Por qué Regresión Lineal y no Random Forest?

> [!IMPORTANT]
> **Un árbol de decisión (o Random Forest) no puede extrapolar.**
> En una versión inicial se evaluó **Random Forest**, pero se reemplazó por **Regresión Lineal** por una razón matemática y física fundamental:
>
> - **Limitación de los árboles:** Un árbol divide el espacio de entrada en particiones discretas y predice la media de las observaciones de entrenamiento dentro de cada hoja. Ante un valor fuera del rango histórico (por ejemplo, un invierno más frío que el máximo observado o una proyección futura), un Random Forest **no extrapola**: se estanca en el valor constante de la hoja extrema.
> - **Ventaja de la Regresión Lineal sobre Grados-Día (HDD):**
>   $$\text{Consumo (m}^3\text{)} = \alpha \cdot \text{HDD} + \beta$$
>   Responde proporcionalmente al frío exterior en línea con la física de transferencia térmica ($Q = U \cdot A \cdot \Delta T$), extrapola de forma coherente y ofrece coeficientes físicamente interpretables ($\alpha$: pérdida térmica por grado-día; $\beta$: carga base constante de agua caliente sanitaria).

---

## 🛠️ Tecnologías Utilizadas

* **Python 3**
* **Streamlit** (interfaz web interactiva)
* **Scikit-learn** (`LinearRegression`)
* **Pandas & NumPy** (procesamiento de datos y cálculo numérico)
* **Plotly** (gráficos interactivos con bandas de incertidumbre)
* **Open-Meteo Historical Weather API / DWD** (grados-día de Frankfurt am Main)

---

## 📁 Estructura del Proyecto

```text
├── config.py                       # Fuente única de verdad (supuestos económicos, técnicos y climáticos)
├── weather.py                      # Descarga Open-Meteo y cálculo de Grados-Día (VDI 2067)
├── calculations.py                 # Funciones puras de modelado lineal, incertidumbre y ROI
├── translations.py                 # Diccionario i18n completo (Español, English, Deutsch)
├── app.py                          # Aplicación principal de Streamlit
├── notebook_gas.ipynb              # Notebook reproducible (sin %pip install)
├── data/
│   └── historical_consumption.csv  # Serie anonimizada de consumos y HDD (sin datos privados)
├── .streamlit/
│   └── config.toml                 # Configuración para despliegue en Streamlit Cloud
├── scripts/
│   └── clean_repo_setup.sh         # Helper de publicación en repositorio limpio
├── test_keys.py                    # Verificación de integridad de traducciones
├── test_model.py                   # Tests unitarios de física, incertidumbre y consistencia
├── requirements.txt                # Dependencias Python
└── .gitignore                      # Excluye el export Excel del contador y la presentación PPTX
```

---

## 🚀 Instalación y Ejecución Local

1. **Clona el repositorio:**
   ```bash
   git clone https://github.com/anacolinaarismendi/Gas-to-heatpump-advisor.git
   cd Gas-to-heatpump-advisor
   ```

2. **Crea y activa un entorno virtual:**
   ```bash
   python3 -m venv .venv
   source .venv/bin/activate  # En Windows: .venv\Scripts\activate
   ```

3. **Instala las dependencias:**
   ```bash
   pip install -r requirements.txt
   ```

4. **Ejecuta los tests:**
   ```bash
   python test_keys.py
   python -m unittest test_model.py
   ```

5. **Lanza la app:**
   ```bash
   streamlit run app.py
   ```

---

## 🌍 Despliegue en Streamlit Community Cloud

La aplicación está desplegada en vivo en: **[https://gas-to-heatpump-advisor-hea.streamlit.app](https://gas-to-heatpump-advisor-hea.streamlit.app)**

Para desplegar tu propia instancia en [Streamlit Community Cloud](https://share.streamlit.io/):
1. Haz fork o sube este repositorio (`anacolinaarismendi/Gas-to-heatpump-advisor`) a tu cuenta de GitHub.
2. En Streamlit Community Cloud, pulsa **"New app"**, selecciona la rama `main` y el archivo principal `app.py`.
3. Pulsa **"Deploy"**. No requiere claves de API (Open-Meteo es abierto y cuenta con caché local de respaldo).

---

## 🔒 Privacidad de Datos

El archivo de exportación original del contador (`.xlsx`) y la presentación del edificio (`.pptx`) están excluidos permanentemente mediante `.gitignore` y no forman parte del historial de Git. El repositorio solo incluye el agregado anual anonimizado (`data/historical_consumption.csv`).
