# 🌊 NEYTHAL - Ocean Intelligence

### AI - Powered Marine Ecosystem, Climate Intelligence & Blue Bioenergy Platform

**Ocean Intelligence. Blue Energy. A Sustainable Future.**

[![Python](https://img.shields.io/badge/Python-3.10%2B-blue?logo=python)](https://www.python.org/)
[![Streamlit](https://img.shields.io/badge/Framework-Streamlit-FF4B4B?logo=streamlit)](https://streamlit.io/)
[![Platform](https://img.shields.io/badge/Focus-Ocean%20%26%20Climate-087E8B)](https://github.com/barathikanimozhi/Neythal---Ocean-Intelligence)

**NEYTHAL (நெய்தல்)** takes its name from *Neithal*, the coastal seashore landscape in classical Tamil literature. Inspired by the relationship between coastal communities and the ocean, NEYTHAL brings marine environmental information, interactive visualizations and prototype AI-based decision-support tools into one platform.

Developed for **BUILD 2036 - Climate & Clean Energy**, NEYTHAL explores how technology can support marine ecosystem awareness, responsible blue-energy exploration and coastal sustainability.

---

## 🌍 The Problem

Marine and coastal ecosystems are facing increasing environmental pressures:

- Rising sea - surface temperatures and marine heat stress.
- Threats to coral reefs, seagrass meadows and mangrove ecosystems.
- Biodiversity information spread across multiple databases.
- Changing ocean conditions and water - quality indicators.
- The need for responsible, sustainable blue - economy opportunities.
- Difficulty accessing and interpreting different environmental datasets together.

Understanding these changes requires information from multiple scientific sources. NEYTHAL aims to make selected environmental information easier to explore through a unified dashboard.

## 💡 Our Solution

NEYTHAL is a Streamlit-based marine intelligence platform that combines:

- Ocean and climate data visualization.
- Marine species occurrence exploration.
- Coastal habitat reference mapping.
- Prototype environmental risk analysis.
- Seaweed-based bioenergy scenario estimation.
- Blue - carbon scenario estimation.
- User - controlled ocean future simulations.
- Environmental indicator and early - warning interpretation.

The initial pilot focus is the **Gulf of Mannar, Tamil Nadu, India**, with additional enabled regional profiles.

---

## 🚀 Core Features

NEYTHAL currently provides nine core tools, organized into three groups.

### 1. Observe - Understand the Ocean

| Module | Description |
|---|---|
| 🐚 **Ocean Overview** | Displays selected sea-surface temperature, temperature anomaly, Degree Heating Weeks and a prototype monitoring - priority score. |
| 🌡️ **Climate Monitor** | Explores historical sea - surface temperature, temperature anomalies and coral heat - stress indicators. |
| 🐠 **Marine Life Explorer** | Visualizes marine species occurrence records, observation locations and species information. |
| 🪸 **Habitat Intelligence** | Maps coral reef, mangrove, seagrass and protected-area reference layers. |

### 2. Estimate - Explore Sustainable Possibilities

| Module | Description |
|---|---|
| ⚡ **BlueEnergy AI** | Explores hypothetical electricity generation from cultivated seaweed biomass using editable methane - yield, efficiency and process-energy assumptions. |
| 🌿 **BlueCarbon AI** | Estimates illustrative carbon accumulation scenarios for selected coastal ecosystems. |
| 🔮 **Ocean Digital Twin** | Allows users to change warming, habitat - pressure and pollution - pressure assumptions and compare resulting prototype risk scores. |

### 3. Protect - Support Environmental Awareness

| Module | Description |
|---|---|
| 🚨 **Early Warning Centre** | Interprets NOAA coral heat - stress thresholds and prototype monitoring-priority scores. |
| ⚠️ **Pollution Watch** | Visualizes chlorophyll-a observations as an indicator of algal biomass and supports further investigation. |

---

## 🧠 AI & Environmental Intelligence

NEYTHAL includes a modular prototype analysis engine.

### OceanRisk AI

Calculates a prototype monitoring-priority score using selected environmental indicators:

- Sea - surface temperature anomaly.
- Habitat pressure.
- Pollution pressure.

The score is designed as an explainable screening aid. It is not a validated prediction of ecological damage.

### OceanFuture AI

Allows users to explore hypothetical warming and environmental - pressure scenarios and observe how the prototype risk score changes.

It is a user - controlled what - if model, not a climate forecast.

### BlueEnergy AI

Explores the potential conversion of cultivated seaweed biomass into biogas and electricity.

The calculation considers:

- Dry biomass.
- Assumed methane yield.
- Electrical conversion efficiency.
- Processing duration.
- Harvesting, transport, preparation and digester energy requirements.

Outputs depend on the assumptions supplied by the user. They are not measured energy production or proof of commercial feasibility.

### BlueCarbon AI

Estimates illustrative carbon accumulation using:

- Ecosystem area.
- Annual carbon accumulation rate.
- Scenario duration.
- Carbon and carbon - dioxide - equivalent units.

These estimates are not verified local carbon inventories or carbon credits.

### Pollution Analysis

The supporting analysis engine can summarize chlorophyll-a observations and identify unusually high values relative to a historical baseline.

An unusual chlorophyll-a observation indicates a possible change in algal biomass. It does not establish pollution or its cause.

---

## 🗺️ Geographic Coverage

NEYTHAL uses configurable regional profiles.

**Current enabled regional profiles:**

1. Gulf of Mannar, Tamil Nadu — primary pilot.
2. Palk Bay, Tamil Nadu.
3. Gulf of Kachchh, Gujarat.
4. Lakshadweep Islands.
5. Andaman and Nicobar Islands.
6. Chilika Lagoon, Odisha.

Regional profiles define approximate coordinates and bounding boxes. Actual data availability and coverage vary by dataset and region.

The presence of a regional profile does not mean every environmental dataset is available or validated for that region.

---

## 📡 Environmental Data Sources

NEYTHAL connects to selected public environmental data services.

| Data source | Application |
|---|---|
| [NOAA Coral Reef Watch](https://coralreefwatch.noaa.gov/) | Sea-surface temperature, temperature anomalies and Degree Heating Weeks. |
| [NOAA CoastWatch](https://coastwatch.noaa.gov/) | Access to ocean-colour and chlorophyll-a data services. |
| [NASA Ocean Color](https://oceancolor.gsfc.nasa.gov/) | Satellite ocean-colour data, including MODIS-Aqua chlorophyll-a products. |
| [OBIS](https://obis.org/) | Marine biodiversity and species occurrence records. |
| [UNEP-WCMC](https://www.unep-wcmc.org/) | Coral reef and seagrass distribution reference layers. |
| [Global Mangrove Watch](https://www.globalmangrovewatch.org/) | Mangrove distribution reference layer. |
| [Protected Planet / WDPA](https://www.protectedplanet.net/) | Protected-area reference information. |

### Data interpretation

- NOAA Coral Reef Watch temperature information is retrieved for a selected approximately 5 km satellite pixel, not an entire coastal region.
- Chlorophyll-a is based on satellite observations and can be affected by cloud cover, shallow water and other conditions.
- OBIS provides occurrence records, not a complete count of marine populations.
- Habitat layers are reference distributions and do not establish present-day habitat condition.
- Data retrieval and observation dates vary by source.

The application includes data provenance and limitation information where available. Refreshing the application does not guarantee real-time observations.

---

## 🛠️ Technology Stack

| Technology | Purpose |
|---|---|
| Python | Core programming language |
| Streamlit | Interactive web application |
| Pandas | Environmental data processing |
| NumPy | Numerical calculations and demo data |
| Plotly | Interactive charts and maps |
| Requests | External data-service communication |
| HTML & CSS | Visual styling and ocean-themed animations |
| Git & GitHub | Version control and collaboration |
| Visual Studio Code | Development environment |

---

## 🎨 User Interface

NEYTHAL includes:

- Ocean-inspired visual design.
- Dark and light themes.
- Animated ocean background and wave effects.
- Interactive dashboard cards.
- Responsive layouts.
- Interactive charts and maps.
- Reduced-motion support for accessibility.

---

## 💻 Installation & Setup

Follow these instructions to run NEYTHAL on Windows.

### Step 1 - Clone the repository

Open PowerShell or the VS Code terminal:

```powershell
git clone https://github.com/barathikanimozhi/Neythal---Ocean-Intelligence.git
```

Move into the project directory:

```powershell
cd Neythal---Ocean-Intelligence
```

### Step 2 - Create a virtual environment

```powershell
python -m venv .venv
```

### Step 3 - Activate the environment

```powershell
.\.venv\Scripts\Activate.ps1
```

If PowerShell blocks activation, run:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
```

Then activate the environment again.

### Step 4 - Install dependencies

```powershell
python -m pip install --upgrade pip
pip install -r requirements.txt
```

### Step 5 - Launch NEYTHAL

```powershell
streamlit run app.py
```

Open the local URL displayed in your terminal. The default is:

```text
http://localhost:8501
```

### Optional - Run the model tests

```powershell
python tests\test_models.py
```

---

## 🧪 Demo Mode

NEYTHAL includes a synthetic demo-data option for testing the dashboard when live environmental data is unavailable.

Demo data is generated for interface and calculation testing only.

**Synthetic observations must never be interpreted as real marine measurements or used as evidence of actual environmental conditions.**

---

## 📁 Project structure

| Path | Purpose |
|---|---|
| `app.py` | Dashboard: navigation, pages, charts, maps |
| `check_noaa.py` | Prints what the NOAA server answers (diagnostics) |
| `conftest.py` | Lets pytest import the modules package |
| `modules/regions.py` | Allow-listed regions, bounding boxes, sample points |
| `modules/data_sources.py` | NOAA, OBIS, chlorophyll and habitat retrieval |
| `modules/theme.py` | Light/dark palettes and the animated ocean scene |
| `modules/models.py` | Risk score, energy, carbon and what-if calculations |
| `modules/models_ai.py` | Risk score variant used by the AI engine |
| `modules/ai_engine.py` | Combines risk, chlorophyll anomaly and alerts |
| `modules/pollution.py` | Chlorophyll anomaly analysis |
| `modules/alerts.py` | Alert levels and wording |
| `modules/energy.py`, `modules/carbon.py` | Energy and carbon calculation helpers |
| `modules/compare.py` | Region comparison helpers (not yet on a page) |
| `tests/` | Unit tests for every model module |
| `.streamlit/config.toml` | Local-only server and security settings |

---

## 🌱 Scientific Responsibility & Limitations

Environmental interpretation must be careful, transparent and evidence-based.

NEYTHAL follows these principles:

1. **Species observations are not population counts.** Occurrence records depend on sampling and reporting effort.
2. **Chlorophyll-a is an indicator, not proof of pollution.** Natural algal blooms, upwelling and other processes can affect measurements.
3. **Habitat maps are reference layers.** They do not confirm current habitat condition or prove that an unmapped location is habitat - free.
4. **Seaweed and seagrass are different.** Seaweed cultivation may be explored as a bioenergy feedstock, while seagrass is treated as a habitat and blue - carbon asset. Seagrass must not be harvested for energy.
5. **Energy estimates are hypothetical.** Actual production depends on feedstock properties, conversion performance, logistics and energy consumption.
6. **Carbon estimates are scenarios.** They do not establish measured carbon stocks, additionality, permanence or eligibility for carbon credits.
7. **Risk scores are prototype screening indicators.** They are not validated ecological damage predictions or official warnings.
8. **Missing data are not zero risk.** Unavailable observations must not be interpreted as proof of safe conditions.

NEYTHAL is a prototype decision-support and educational platform. It is not a substitute for scientific field surveys, expert assessments, regulatory approvals or official environmental and safety advisories.

---

## 🔮 Future Scope

Potential future development includes:

- More authoritative regional environmental datasets.
- Improved habitat - condition and spatial analysis.
- Additional coastal environmental indicators.
- Improved validation using field measurements.
- Expanded coastal change monitoring.
- Community - supported environmental observation workflows.
- More detailed blue - energy feasibility analysis.
- Integration of additional government and scientific data services.

These are potential development directions, not claims of currently operational features.

---

## 👥 Team

**Elvarix Systems**
A two - member development team working on marine environmental intelligence, data integration, interactive visualization and prototype AI decision-support tools.

**Team members:**
- Barathi Kanimozhi K - Dashboard, data integration, regions, theme, environmental models
- Guhasree Ramamurthy - AI engine, alerts, testing

---

## 🏆 Hackathon Theme

**BUILD 2036 - Climate & Clean Energy**

NEYTHAL explores how accessible environmental intelligence and responsible technology can contribute to marine conservation and sustainable blue-economy thinking.

---

<p align="center">

### 🌊 NEYTHAL - நெய்தல்

**Ocean Intelligence. Blue Energy. A Sustainable Future.**

*Understanding our oceans. Protecting our coastlines. Exploring a sustainable blue future.*
*Coast Understood*

</p>


