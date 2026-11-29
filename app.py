"""Neythal: coastal intelligence dashboard (prototype)."""
import html

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

from modules import data_sources as ds
from modules import theme
from modules.ai_engine import analyse_region
from modules.models import (blue_carbon_estimate, energy_estimate, ocean_future_scenario,
                            ocean_risk_score, tc_to_tco2e)
from modules.regions import REGIONS, get_region

st.set_page_config(page_title="Neythal: coastal intelligence", page_icon="🌊", layout="wide")

PAGES = {  # key: (icon, title, description, group)
    "overview": ("🐚", "Overview", "Latest sea temperature, stress and risk at a glance.", "Observe"),
    "climate": ("🌡️", "Climate monitor", "Sea-surface temperature, anomaly and heat stress over 90 days.", "Observe"),
    "life": ("🐠", "Marine life", "Where species have been recorded in the region.", "Observe"),
    "habitat": ("🪸", "Habitats", "Reefs, seagrass, mangroves and protected areas.", "Observe"),
    "energy": ("⚡", "Blue energy", "Cultivated seaweed to biogas: a what-if calculator.", "Estimate"),
    "carbon": ("🌿", "Blue carbon", "Seagrass conservation carbon scenarios.", "Estimate"),
    "twin": ("🔮", "Digital twin", "Warm the sea and watch the risk score respond.", "Estimate"),
    "warning": ("🚨", "Early warning", "Heat-stress levels from NOAA thresholds.", "Protect"),
    "pollution": ("⚠️", "Pollution watch", "Satellite chlorophyll-a: an indicator of algal growth and water quality.", "Protect"),
}
ORDER = ["home"] + list(PAGES)
LABEL = {"home": "🏠 Home", **{k: f"{v[0]} {v[1]}" for k, v in PAGES.items()}}

st.session_state.setdefault("nav", "home")


def go_to(key):
    st.session_state["nav"] = key


def _jump():
    if st.session_state.get("jump"):
        st.session_state["nav"] = st.session_state["jump"]
    st.session_state["jump"] = None


mode = "dark" if st.session_state.get("dark", False) else "light"
theme.inject(mode)
PAL = theme.PALETTES[mode]

# ---------------- sidebar ----------------
with st.sidebar:
    st.markdown("### 🌊 Neythal")
    st.selectbox("Jump to", [k for k in ORDER if k != "home"], index=None, key="jump",
                 format_func=lambda k: LABEL[k], placeholder="Search a tool…", on_change=_jump)
    st.radio("Go to", ORDER, key="nav", format_func=lambda k: LABEL[k], label_visibility="collapsed")
    st.divider()
    region_key = st.selectbox("Region", [k for k, r in REGIONS.items() if r.enabled],
                              format_func=lambda k: REGIONS[k].name)
    st.caption("Palk Bay is planned, not enabled.")
    map_style = st.selectbox("Map style", ["Satellite", "Light", "Dark"])
    demo = st.toggle("Demo data (synthetic)", key="demo", help="Fake data for layout testing only.")
    st.toggle("Dark mode", key="dark")
    if st.button("Refresh data"):
        st.cache_data.clear()
        st.rerun()

region = get_region(region_key)
page = st.session_state["nav"]


# ---------------- data ----------------
@st.cache_data(ttl=3600, show_spinner=False)
def _noaa(key):
    r = get_region(key)
    return ds.fetch_noaa_series(r.lat, r.lon)


@st.cache_data(ttl=86400, show_spinner=False)
def _habitat(kind, key):
    return ds.fetch_habitat(kind, get_region(key))


@st.cache_data(ttl=3600, show_spinner=False)
def _chl(key):
    r = get_region(key)
    return ds.fetch_chlorophyll(r.lat, r.lon)


@st.cache_data(ttl=3600, show_spinner=False)
def _obis(key):
    return ds.fetch_obis(get_region(key).wkt)


def load(kind):
    if demo:
        return {"noaa": ds.demo_series, "chl": ds.demo_chlorophyll}.get(kind, lambda: ds.demo_obis(region))()
    try:
        with st.spinner("Contacting data source…"):
            return {"noaa": _noaa, "chl": _chl}.get(kind, _obis)(region.key)
    except ds.DataUnavailable as exc:
        st.error(f"Data unavailable: {exc} Try Refresh data, or switch on Demo data to test the layout.")
        return None


def passport(res):
    meta = res["meta"]
    theme.chip("Demo data: synthetic" if meta["synthetic"] else "Live source", demo=meta["synthetic"])
    with st.expander("Data passport"):
        st.table(pd.DataFrame({"Field": [k for k in meta if k != "synthetic"],
                               "Value": [str(v) for k, v in meta.items() if k != "synthetic"]}))


ESRI = "https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/{z}/{y}/{x}"
MARK = {"Satellite": "#FFD54A", "Light": "#B3261E", "Dark": "#4FD1C5"}
HAB_COLOR = {"coral": "#FF4D8D", "seagrass": "#2EE6A6", "mangrove": "#1FA34A", "protected": "#FFB300"}


def map_layout(fig, zoom=7):
    mp = dict(center=dict(lat=region.lat, lon=region.lon), zoom=zoom)
    if map_style == "Satellite":
        mp.update(style="white-bg", layers=[dict(sourcetype="raster", source=[ESRI], below="traces",
                                                 sourceattribution="Imagery © Esri, Maxar, Earthstar Geographics")])
    else:
        mp["style"] = "carto-darkmatter" if map_style == "Dark" else "carto-positron"
    fig.update_layout(map=mp, legend=dict(bgcolor=PAL["surface"], font=dict(color=PAL["ink"])))
    return fig


def box_trace():
    return go.Scattermap(lat=[region.south, region.south, region.north, region.north, region.south],
                         lon=[region.west, region.east, region.east, region.west, region.west], mode="lines",
                         line=dict(color="#FFFFFF" if map_style != "Light" else "#0A2530", width=2),
                         name="Region box", hoverinfo="skip")


def style(fig, h=340):
    fig.update_layout(height=h, margin=dict(l=8, r=8, t=30, b=8), paper_bgcolor="rgba(0,0,0,0)",
                      plot_bgcolor="rgba(0,0,0,0)", font=dict(color=PAL["ink"]),
                      colorway=[PAL["accent"], PAL["pearl"], "#E4572E"], legend_title_text="",
                      hoverlabel=dict(bgcolor=PAL["surface"], font=dict(color=PAL["ink"]), bordercolor=PAL["accent"]),
                      modebar=dict(bgcolor="rgba(0,0,0,0)", color=PAL["muted"], activecolor=PAL["accent"]))
    fig.update_xaxes(gridcolor=PAL["line"])
    fig.update_yaxes(gridcolor=PAL["line"])
    return fig


def band(score):
    return "No data" if score is None else next(
        (n for lim, n in ((25, "Low"), (50, "Moderate"), (75, "High")) if score < lim), "Very high")


def latest(df, col):
    s = df[col].dropna()
    return None if s.empty else float(s.iloc[-1])


def head(key):
    icon, title, desc, _ = PAGES[key]
    theme.hero(f"{icon} {title}", desc, page=True)


def fmt(v, unit, d=2):
    return "No data" if v is None else f"{v:.{d}f} {unit}"


# ---------------- pages ----------------
def page_home():
    theme.hero("Neythal", "The coast, understood. Neythal is the Sangam-era Tamil word for the seashore "
               "landscape. This prototype brings sea temperature, species records and blue-energy "
               "what-ifs together, starting with the Gulf of Mannar.", tamil="நெய்தல்")
    st.caption("Pick a tool below, use the search box in the sidebar, or the list on the left.")
    for group in ("Observe", "Estimate", "Protect"):
        keys = [k for k, v in PAGES.items() if v[3] == group]
        st.subheader(group)
        for col, k in zip(st.columns(len(keys)), keys):
            icon, title, desc, _ = PAGES[k]
            with col.container(key=f"tile_{k}"):
                st.markdown(f'<div class="tile-t">{icon} {html.escape(title)}</div>'
                            f'<div class="tile-d">{html.escape(desc)}</div>', unsafe_allow_html=True)
                st.button("Open", key=f"open_{k}", on_click=go_to, args=(k,))


def page_overview():
    head("overview")
    res = load("noaa")
    if not res:
        return
    passport(res)
    df = res["df"]
    sst, anom, dhw = latest(df, "CRW_SST"), latest(df, "CRW_SSTANOMALY"), latest(df, "CRW_DHW")
    risk = ocean_risk_score(anom)
    a, b, c, d = st.columns(4)
    a.metric("Sea temperature", fmt(sst, "°C"))
    b.metric("Anomaly", fmt(anom, "°C"))
    c.metric("Heat stress (DHW)", fmt(dhw, "°C-weeks"))
    d.metric("Priority score", "No data" if risk is None else f"{risk['score']} · {band(risk['score'])}")
    st.caption("The score counts temperature only. Set habitat and pollution pressure yourself in the "
               "Digital twin. It is a screening aid, not a damage prediction.")
    
    fig = px.line(
        df,
        x="time",
        y="CRW_SST",
        markers=True,
        labels={
            "time": "Observation date",
            "CRW_SST": "Sea temperature (°C)"
        },
        title="90-day sea-surface temperature trend"
    )

    fig.update_traces(
        line=dict(width=3),
        marker=dict(size=5)
    )

    fig.update_layout(
        xaxis_title="Observation date (UTC)",
        yaxis_title="Sea temperature (°C)",
        hovermode="x unified"
    )

    st.plotly_chart(style(fig, 420), width="stretch")


def page_climate():
    head("climate")
    res = load("noaa")
    if not res:
        return
    passport(res)
    df = res["df"]
   
    tabs = st.tabs(["Temperature", "Anomaly", "Heat stress"])

    for tab, col, lab in zip(
        tabs,
        ("CRW_SST", "CRW_SSTANOMALY", "CRW_DHW"),
        ("°C", "°C above long-term mean", "°C-weeks")
    ):
        with tab:
            if col == "CRW_DHW":
                st.caption(
                    "Degree Heating Weeks (DHW) measures accumulated "
                    "coral bleaching heat stress over the previous "
                    "12 weeks. A value of 0 means no qualifying "
                    "heat stress was accumulated in this period "
                    "at the selected satellite pixel. This does "
                    "not mean the entire region has no ecological stress."
                )
            fig = (
                px.bar if col == "CRW_SSTANOMALY" else px.line
            )(
                df,
                x="time",
                y=col,
                labels={"time": "", col: lab}
            )

            st.plotly_chart(style(fig), width="stretch")

    st.download_button(
        "Download CSV",
        df.to_csv(index=False),
        "neythal_noaa_series.csv",
        "text/csv"
    )
    



def page_life():
    head("life")

    res = load("obis")
    if not res:
        return

    passport(res)
    df = res["df"].copy()

    st.warning(
        "Records show where species were observed, not how many exist. "
        "Sampling effort is uneven, and a blank area does not mean absence."
    )

    # Clean species names for filtering
    df["scientificName"] = (
        df["scientificName"].fillna("Unknown").astype(str)
    )

    st.subheader("Explore marine species")

    # Search by scientific name
    search = st.text_input(
        "Search species",
        placeholder="Example: Halophila or Dugong"
    )

    filtered = df.copy()

    if search.strip():
        filtered = filtered[
            filtered["scientificName"].str.contains(
                search.strip(), case=False, na=False, regex=False
            )
        ]

    # Add filters only for taxonomic fields available in the data
    
    species = sorted(filtered["scientificName"].unique().tolist())

    # Summary metrics
    a, b = st.columns(2)
    a.metric("Filtered observations", len(filtered))
    b.metric(
        "Species displayed",
        filtered["scientificName"].nunique()
    )

    if filtered.empty:
        st.info("No observations match the selected filters.")
        return

    # Observation map
    st.subheader("Observation locations")

    map_df = filtered.dropna(
        subset=["decimalLatitude", "decimalLongitude"]
    ).copy()

    if not map_df.empty:
        hover_text = []

        for _, row in map_df.iterrows():
            date = row.get("eventDate", "Date not supplied")
            hover_text.append(
                f"Species: {row['scientificName']}<br>"
                f"Observation date: {date}"
            )

        fig = go.Figure([
            box_trace(),
            go.Scattermap(
                lat=map_df["decimalLatitude"],
                lon=map_df["decimalLongitude"],
                mode="markers",
                text=hover_text,
                hoverinfo="text",
                name="Species observations",
                marker=dict(
                    size=9,
                    color=MARK[map_style],
                    opacity=0.85
                )
            )
        ])

        st.plotly_chart(
            style(map_layout(fig), 460),
            width="stretch"
        )
    else:
        st.info("No valid coordinates are available for these records.")

    # Species observation chart
    st.subheader("Species observation records")

    top = (
        filtered["scientificName"]
        .value_counts()
        .head(15)
        .rename_axis("Species")
        .reset_index(name="Records")
    )

    fig = px.bar(
        top,
        x="Records",
        y="Species",
        orientation="h",
        labels={"Records": "Observation records"}
    )

    st.plotly_chart(
        style(fig),
        width="stretch"
    )

    # Observation details
    st.subheader("Observation details")

    preferred_columns = [
        "scientificName",
        "eventDate",
        "decimalLatitude",
        "decimalLongitude",
        "phylum",
        "class",
        "order",
        "family",
        "basisOfRecord",
        "datasetName"
    ]

    available_columns = [
        col for col in preferred_columns
        if col in filtered.columns
    ]

    st.dataframe(
        filtered[available_columns].head(100),
        width="stretch",
        hide_index=True
    )

    st.caption(
        "Showing up to 100 matching records in the details table. "
        "Record counts represent database observations, not population size."
    )



def page_habitat():
    head("habitat")
    st.caption("Reference maps from UNEP-WCMC and partners. They show where habitat was mapped in the past, "
               "not today's extent, and a blank area does not prove absence.")
    picks = st.multiselect("Layers", list(ds.HABITAT), default=list(ds.HABITAT),
                           format_func=lambda k: ds.HABITAT[k][1])
    fig, rows, cols = go.Figure([box_trace()]), [], st.columns(max(len(picks), 1))
    for col, k in zip(cols, picks):
        label = ds.HABITAT[k][1]
        try:
            with st.spinner(f"Loading {label.lower()}…"):
                res = _habitat(k, region.key)
        except ds.DataUnavailable as exc:
            col.error(f"{label}: {exc} Try Refresh data.")
            continue
        col.metric(label, f"{res['n']} polygons")
        rows.append({"Layer": label, **{f: str(v) for f, v in res["meta"].items() if f in
                     ("Source", "Observation period", "Retrieved (UTC)", "Limitations")}})
        if res["n"]:
            colr = HAB_COLOR[k]
            fig.add_trace(go.Choroplethmap(
                geojson=res["geojson"], locations=list(range(res["n"])), z=[1] * res["n"],
                featureidkey="properties.nid", colorscale=[[0, colr], [1, colr]], showscale=False,
                text=res["names"], hoverinfo="text", name=label, showlegend=True,
                marker=dict(opacity=0.25 if k == "protected" else 0.6, line=dict(color=colr, width=2))))
        else:
            col.caption("No polygons from this layer fall in the region box.")
    st.plotly_chart(style(map_layout(fig), 480), width="stretch")
    if rows:
        with st.expander("Data passport for each layer"):
            st.table(pd.DataFrame(rows))
    st.caption("Seagrass shown here is for conservation context only. Never harvest it for energy.")



def _point_in_ring(lon, lat, ring):
    """Basic GeoJSON point-in-ring test."""
    inside = False
    j = len(ring) - 1

    for i in range(len(ring)):
        xi, yi = ring[i][0], ring[i][1]
        xj, yj = ring[j][0], ring[j][1]

        crosses = (
            (yi > lat) != (yj > lat)
            and lon < (xj - xi) * (lat - yi) / (yj - yi + 1e-15) + xi
        )

        if crosses:
            inside = not inside

        j = i

    return inside


def _point_in_habitat_geometry(lon, lat, geometry):
    """Check whether a point falls inside a GeoJSON Polygon or MultiPolygon."""
    if not isinstance(geometry, dict):
        return False

    geom_type = geometry.get("type")
    coordinates = geometry.get("coordinates", [])

    polygons = (
        [coordinates] if geom_type == "Polygon"
        else coordinates if geom_type == "MultiPolygon"
        else []
    )

    for polygon in polygons:
        if not polygon:
            continue

        outer = polygon[0]

        if not _point_in_ring(lon, lat, outer):
            continue

        # A point inside a polygon hole is not inside the habitat.
        in_hole = any(
            _point_in_ring(lon, lat, hole)
            for hole in polygon[1:]
        )

        if not in_hole:
            return True

    return False


def _find_mapped_habitat_overlaps(lat, lon, region_key):
    """Check a proposed point against available mapped habitat polygons."""
    overlaps = []
    unavailable = []

    for kind in ("coral", "seagrass", "mangrove", "protected"):
        try:
            result = _habitat(kind, region_key)
            features = result["geojson"]["features"]

            for feature in features:
                geometry = feature.get("geometry", {})

                if _point_in_habitat_geometry(lon, lat, geometry):
                    overlaps.append(ds.HABITAT[kind][1])
                    break

        except (ds.DataUnavailable, KeyError, TypeError, ValueError):
            unavailable.append(ds.HABITAT[kind][1])

    return sorted(set(overlaps)), unavailable


def page_energy():
    head("energy")

    st.info(
        "Cultivated seaweed or macroalgae only. "
        "Never harvest seagrass, and avoid wild beds."
    )

    st.subheader("How seaweed becomes energy")

    st.markdown("""
    **1. Cultivation** — Grow permitted seaweed in a suitable,
    environmentally screened marine location.

    **2. Harvest and preparation** — Collect cultivated biomass,
    remove unwanted material and measure dry weight.

    **3. Anaerobic digestion** — Microorganisms break down
    prepared biomass inside an oxygen-free digester.

    **4. Biogas production** — The process produces biogas
    containing methane. Actual yield depends on feedstock
    and digestion conditions.

    **5. Electricity generation** — Use biogas in a suitable
    generator to produce electricity.

    **6. Waste management** — Treat digestate and wastewater
    safely. Remaining material is not automatically suitable
    for agricultural use.
    """)

    st.divider()
    st.subheader("Energy production calculator")

    a, b = st.columns(2)

    bio = a.number_input(
        "Dry biomass (kg)", 0.0, 1e7, 1000.0, 100.0,
        key="be_biomass"
    )

    days = b.number_input(
        "Processing time (days)", 1, 365, 30,
        key="be_days"
    )

    my = a.number_input(
        "Methane yield (m³ per kg dry biomass), an assumption",
        0.0, 1.0, 0.20, 0.01,
        key="be_yield"
    )

    eff = b.slider(
        "Electrical efficiency, an assumption",
        0.0, 1.0, 0.35, 0.01,
        key="be_efficiency"
    )

    st.caption(
        "Methane yield and electrical efficiency are editable "
        "assumptions, not measurements from a local seaweed farm."
    )

    try:
        r = energy_estimate(bio, my, eff, int(days))
    except ValueError as exc:
        st.error(str(exc))
        return

    st.divider()
    st.subheader("Energy consumed during the process")

    st.caption(
        "Enter estimates for the same biomass batch and processing "
        "period. Leave a value blank if it has not been assessed. "
        "Do not assume an unknown energy cost is zero."
    )

    x, y = st.columns(2)

    harvesting = x.number_input(
        "Harvesting energy (kWh)",
        min_value=0.0, value=None, step=10.0,
        placeholder="Enter estimate",
        key="be_harvesting"
    )

    transport = y.number_input(
        "Transport energy (kWh)",
        min_value=0.0, value=None, step=10.0,
        placeholder="Enter estimate",
        key="be_transport"
    )

    drying = x.number_input(
        "Drying and preparation energy (kWh)",
        min_value=0.0, value=None, step=10.0,
        placeholder="Enter estimate",
        key="be_drying"
    )

    digestion = y.number_input(
        "Digester and pumping energy (kWh)",
        min_value=0.0, value=None, step=10.0,
        placeholder="Enter estimate",
        key="be_digestion"
    )

    other = st.number_input(
        "Other process energy (kWh)",
        min_value=0.0, value=None, step=10.0,
        placeholder="Enter estimate",
        key="be_other"
    )

    process_values = [
        harvesting, transport, drying, digestion, other
    ]

    energy_complete = all(
        value is not None for value in process_values
    )

    gross_electricity = r["electricity_kwh"]

    st.divider()
    st.subheader("Energy results")

    c = st.columns(4)

    c[0].metric(
        "Methane",
        f"{r['methane_m3']:,.1f} m³"
    )

    c[1].metric(
        "Gross energy",
        f"{r['gross_energy_kwh']:,.0f} kWh"
    )

    c[2].metric(
        "Gross electricity",
        f"{gross_electricity:,.0f} kWh"
    )

    if energy_complete:
        process_energy = sum(process_values)
        net_electricity = gross_electricity - process_energy

        c[3].metric(
            "Net electricity",
            f"{net_electricity:,.0f} kWh"
        )

        d, e = st.columns(2)

        d.metric(
            "Process energy consumed",
            f"{process_energy:,.0f} kWh"
        )

        e.metric(
            "Net average power",
            f"{net_electricity / (int(days) * 24):,.2f} kW"
        )

        if net_electricity > 0:
            st.success(
                "Positive estimated electricity balance under "
                "the assumptions entered. This is not a verified "
                "life-cycle assessment."
            )
        else:
            st.warning(
                "The entered process energy equals or exceeds "
                "gross electricity. This scenario does not show "
                "a net electricity benefit."
            )

    else:
        c[3].metric("Net electricity", "Not assessed")

        st.warning(
            "Gross electricity is estimated, but net electricity "
            "cannot yet be assessed. Complete all five process-energy "
            "inputs before interpreting the energy balance."
        )

    st.caption(
        "Methane energy content uses 9.94 kWh/m³ as an illustrative "
        "assumption. Gross electricity is before parasitic loads. "
        "This calculator is not a measured life-cycle assessment."
    )

    st.subheader("Low, central and high scenarios")

    rows = []

    for name, factor in (
        ("Low (×0.5)", 0.5),
        ("Central", 1.0),
        ("High (×1.5)", 1.5)
    ):
        scenario = energy_estimate(
            bio, my * factor, eff, int(days)
        )

        scenario_gross = scenario["electricity_kwh"]

        row = {
            "Case": name,
            "Methane yield (m³/kg)": round(my * factor, 4),
            "Gross electricity (kWh)": round(scenario_gross)
        }

        if energy_complete:
            scenario_net = scenario_gross - sum(process_values)
            row["Net electricity (kWh)"] = round(scenario_net)
        else:
            row["Net electricity (kWh)"] = "Not assessed"

        rows.append(row)

    st.dataframe(
        pd.DataFrame(rows),
        use_container_width=True,
        hide_index=True
    )

    st.divider()
    st.subheader("Environmental suitability screening")

    st.caption(
        "Select Pass only when supported by verified information. "
        "A missing assessment must remain Not assessed."
    )

    choices = ["Not assessed", "Pass", "Fail"]

    checks = {}

    checks["Approved cultivation site"] = st.selectbox(
        "Does the proposed cultivation site have the required approvals?",
        choices, key="be_site_approval"
    )

    checks["Sensitive habitats protected"] = st.selectbox(
        "Have coral, seagrass, mangrove and protected habitats "
        "been assessed and avoided?",
        choices, key="be_habitat_review"
    )

    checks["Water quality assessed"] = st.selectbox(
        "Have water quality and local environmental conditions "
        "been assessed?",
        choices, key="be_water"
    )

    checks["Cultivation species approved"] = st.selectbox(
        "Are the cultivation species and seed source approved?",
        choices, key="be_species"
    )

    checks["Community impacts assessed"] = st.selectbox(
        "Have fishing access and local community impacts "
        "been assessed?",
        choices, key="be_community"
    )

    checks["Waste management planned"] = st.selectbox(
        "Is there a safe digestate and wastewater management plan?",
        choices, key="be_waste"
    )

    st.divider()
    st.subheader("Proposed cultivation site")

    st.caption(
        "Enter the proposed site coordinates, not the centre of "
        "the region. The map check uses the available reference "
        "habitat polygons for the selected region."
    )

    p, q = st.columns(2)

    site_lat = p.number_input(
        "Site latitude",
        min_value=-90.0, max_value=90.0,
        value=None, placeholder="Enter latitude",
        key="be_site_lat"
    )

    site_lon = q.number_input(
        "Site longitude",
        min_value=-180.0, max_value=180.0,
        value=None, placeholder="Enter longitude",
        key="be_site_lon"
    )

    habitat_overlap = []
    habitat_unavailable = []
    site_valid = False

    if site_lat is not None and site_lon is not None:
        site_valid = (
            region.south <= site_lat <= region.north
            and region.west <= site_lon <= region.east
        )

        if not site_valid:
            st.error(
                "The proposed point is outside the selected "
                "region's configured bounding box. Select the "
                "correct region or check the coordinates."
            )
        else:
            with st.spinner("Checking mapped habitat reference layers…"):
                habitat_overlap, habitat_unavailable = (
                    _find_mapped_habitat_overlaps(
                        site_lat, site_lon, region.key
                    )
                )

            if habitat_overlap:
                st.error(
                    "Mapped habitat overlap detected at this point: "
                    + ", ".join(habitat_overlap)
                )

            elif habitat_unavailable:
                st.warning(
                    "Some habitat layers could not be checked: "
                    + ", ".join(habitat_unavailable)
                )

            else:
                st.info(
                    "No overlap was detected in the available "
                    "reference polygons at this point. This does "
                    "not prove the site is habitat-free. Field "
                    "verification is still required."
                )

    else:
        st.info(
            "Enter both site coordinates to run the mapped "
            "habitat screening."
        )

    st.divider()
    st.subheader("Final screening result")

    failed = [
        name for name, value in checks.items()
        if value == "Fail"
    ]

    unverified = [
        name for name, value in checks.items()
        if value == "Not assessed"
    ]

    if habitat_overlap:
        failed.append(
            "Mapped sensitive habitat or protected-area overlap"
        )

    if not site_valid:
        unverified.append("Valid proposed site coordinates")

    if site_valid and habitat_unavailable:
        unverified.append("Complete mapped habitat data")

    if failed:
        st.error(
            "NOT SUITABLE UNDER CURRENT SCREENING: "
            + "; ".join(failed)
        )

        st.warning(
            "Do not treat this location as suitable for cultivation. "
            "Resolve the identified concerns and obtain expert review."
        )

    elif unverified:
        st.warning(
            "INSUFFICIENT INFORMATION: "
            + "; ".join(unverified)
        )

        st.caption(
            "The site cannot yet be classified as environmentally "
            "suitable. Unknown conditions are not assumed safe."
        )

    else:
        st.success(
            "All manual screening checks are marked as passed, "
            "and no mapped overlap was detected at the proposed point."
        )

        st.warning(
            "This is not environmental clearance or certification. "
            "Independent habitat surveys, ecological assessment, "
            "community consultation and regulatory approvals "
            "are still required."
        )

    st.info(
        "Important: this point-based check does not assess the "
        "entire farm footprint, cultivation infrastructure, "
        "hydrodynamic effects, disease risk, invasive-species risk "
        "or cumulative impacts. A missing mapped polygon does not "
        "prove absence of a habitat."
    )



def page_carbon():
    head("carbon")

    st.info(
        "BlueCarbon AI estimates illustrative carbon accumulation "
        "scenarios for seagrass and mangrove conservation. "
        "It is not a measured local carbon inventory or a carbon-credit calculator."
    )

    st.subheader("Why protect blue-carbon habitats?")

    st.markdown("""
    Coastal ecosystems such as **seagrass meadows and mangrove forests**
    can capture carbon and store it in living biomass and sediments.

    Protecting these ecosystems helps preserve habitat, coastal
    biodiversity and the conditions that support long-term carbon storage.

    **Important:** This tool estimates potential accumulation using
    an assumed annual rate. It does not measure existing sediment
    carbon stocks or prove that a conservation project caused
    additional carbon sequestration.
    """)

    st.divider()
    st.subheader("Carbon accumulation calculator")

    ecosystem = st.selectbox(
        "Ecosystem being assessed",
        ["Seagrass meadow", "Mangrove forest"],
        key="bc_ecosystem"
    )

    st.caption(
        "Select the ecosystem represented by your area and rate. "
        "Do not combine seagrass and mangrove areas into one rate "
        "unless you have a justified combined estimate."
    )

    unit = st.radio(
        "Annual accumulation rate unit",
        ["tC", "tCO₂e"],
        horizontal=True,
        key="bc_unit"
    )

    a, b, c = st.columns(3)

    area = a.number_input(
        "Habitat area (hectares)",
        min_value=0.0,
        max_value=1e6,
        value=10.0,
        step=1.0,
        key="bc_area"
    )

    rate = b.number_input(
        f"Annual accumulation rate ({unit}/ha/year)",
        min_value=0.0,
        max_value=100.0,
        value=1.0,
        step=0.1,
        key="bc_rate"
    )

    years = c.number_input(
        "Scenario period (years)",
        min_value=1,
        max_value=100,
        value=5,
        key="bc_years"
    )

    st.caption(
        "The annual rate is an editable assumption. Use a rate "
        "supported by a relevant scientific study or local measurement "
        "for the selected ecosystem. Do not treat the default as a "
        "verified Gulf of Mannar or other regional value."
    )

    try:
        total = blue_carbon_estimate(
            area, rate, int(years)
        )
    except ValueError as exc:
        st.error(str(exc))
        return

    # Convert to both reporting units without mixing them.
    if unit == "tC":
        total_tc = total
        total_co2e = tc_to_tco2e(total)
        annual_tc = rate * area
        annual_co2e = tc_to_tco2e(annual_tc)
    else:
        total_co2e = total
        total_tc = total * (12.0 / 44.0)
        annual_co2e = rate * area
        annual_tc = annual_co2e * (12.0 / 44.0)

    st.divider()
    st.subheader("Estimated scenario results")

    m1, m2, m3 = st.columns(3)

    m1.metric(
        "Estimated carbon",
        f"{total_tc:,.2f} tC"
    )

    m2.metric(
        "CO₂ equivalent",
        f"{total_co2e:,.2f} tCO₂e"
    )

    m3.metric(
        "Scenario period",
        f"{int(years)} years"
    )

    st.caption(
        f"Estimated annual accumulation: {annual_tc:,.2f} tC/year "
        f"or {annual_co2e:,.2f} tCO₂e/year across the entered area."
    )

    st.warning(
        "This is a simplified area × annual rate × time scenario. "
        "It assumes the rate remains constant throughout the period. "
        "It does not account for sediment saturation, habitat loss, "
        "disturbance, changing environmental conditions or uncertainty "
        "in the underlying study."
    )

    st.divider()
    st.subheader("Low, central and high scenarios")

    scenario_rows = []

    for name, factor in (
        ("Low (×0.5)", 0.5),
        ("Central", 1.0),
        ("High (×1.5)", 1.5)
    ):
        scenario_total = total * factor

        if unit == "tC":
            scenario_tc = scenario_total
            scenario_co2e = tc_to_tco2e(scenario_total)
        else:
            scenario_co2e = scenario_total
            scenario_tc = scenario_total * (12.0 / 44.0)

        scenario_rows.append({
            "Scenario": name,
            f"Rate ({unit}/ha/year)": round(rate * factor, 4),
            "Estimated carbon (tC)": round(scenario_tc, 2),
            "Estimated CO₂e (tCO₂e)": round(scenario_co2e, 2)
        })

    st.dataframe(
        pd.DataFrame(scenario_rows),
        use_container_width=True,
        hide_index=True
    )

    st.caption(
        "The low and high cases are sensitivity scenarios created "
        "by changing the entered rate. They are not statistical "
        "confidence intervals."
    )

    st.divider()
    st.subheader("Conservation and evidence screening")

    st.caption(
        "Select Pass only when supported by evidence. Unknown "
        "conditions must remain Not assessed."
    )

    choices = ["Not assessed", "Pass", "Fail"]

    checks = {}

    checks["Habitat boundary verified"] = st.selectbox(
        "Has the area and habitat boundary been verified?",
        choices,
        key="bc_boundary"
    )

    checks["Habitat condition assessed"] = st.selectbox(
        "Has the current condition of the seagrass or mangrove "
        "habitat been assessed?",
        choices,
        key="bc_condition"
    )

    checks["Annual rate supported by evidence"] = st.selectbox(
        "Is the annual accumulation rate supported by a relevant "
        "scientific study or local measurement?",
        choices,
        key="bc_rate_evidence"
    )

    checks["Disturbance risks assessed"] = st.selectbox(
        "Have risks such as dredging, anchoring, coastal development "
        "and habitat disturbance been assessed?",
        choices,
        key="bc_disturbance"
    )

    checks["Long-term protection considered"] = st.selectbox(
        "Is there a credible long-term habitat protection and "
        "monitoring plan?",
        choices,
        key="bc_protection"
    )

    checks["Community and legal requirements assessed"] = st.selectbox(
        "Have community rights, local livelihoods and applicable "
        "legal requirements been assessed?",
        choices,
        key="bc_community"
    )

    failed = [
        name for name, value in checks.items()
        if value == "Fail"
    ]

    unverified = [
        name for name, value in checks.items()
        if value == "Not assessed"
    ]

    st.divider()
    st.subheader("Final conservation screening")

    if failed:
        st.error(
            "CONSERVATION CONCERNS IDENTIFIED: "
            + "; ".join(failed)
        )

        st.warning(
            "The conservation scenario needs review. Do not present "
            "the calculated value as an established climate benefit."
        )

    elif unverified:
        st.warning(
            "INSUFFICIENT EVIDENCE: "
            + "; ".join(unverified)
        )

        st.caption(
            "The carbon calculation can be explored as a scenario, "
            "but the conservation evidence is incomplete."
        )

    else:
        st.success(
            "All listed preliminary conservation checks are marked "
            "as passed."
        )

        st.warning(
            "This does not establish additional carbon sequestration, "
            "permanence, independent verification or carbon-credit eligibility."
        )

    st.info(
        "Protect existing seagrass and mangrove habitats. Do not "
        "harvest or damage seagrass for energy production. Carbon "
        "accumulation estimates must never be used to justify habitat "
        "conversion or destruction."
    )



def page_twin():
    head("twin")

    st.subheader("Ocean Future Scenario Simulator")
    st.caption(
        "Explore how different warming assumptions may change a prototype "
        "ocean monitoring-priority score. This is a user-controlled scenario, "
        "not a validated ecological forecast."
    )

    # --------------------------------------------------
    # 1. LOAD BASELINE NOAA TEMPERATURE ANOMALY
    # --------------------------------------------------
    res = load("noaa")
    base = latest(res["df"], "CRW_SSTANOMALY") if res else None

    if res:
        passport(res)

    if base is None:
        st.warning(
            "No live NOAA anomaly is available for this region. "
            "Enter a starting anomaly manually."
        )

        base = st.number_input(
            "Starting temperature anomaly (°C)",
            min_value=-5.0,
            max_value=5.0,
            value=0.5,
            step=0.1,
            key="twin_base_anomaly",
        )

    base = float(base)

    st.metric(
        "Starting temperature anomaly",
        f"{base:.2f} °C",
    )

    st.divider()

    # --------------------------------------------------
    # 2. ENVIRONMENTAL ASSUMPTIONS
    # --------------------------------------------------
    st.subheader("Environmental assumptions")

    a, b, c = st.columns(3)

    warm = a.slider(
        "Additional warming (°C)",
        min_value=0.0,
        max_value=4.0,
        value=1.0,
        step=0.25,
        key="twin_warming",
    )

    hab = b.slider(
        "Habitat pressure (0–100)",
        min_value=0,
        max_value=100,
        value=20,
        key="twin_habitat",
    )

    pol = c.slider(
        "Pollution pressure (0–100)",
        min_value=0,
        max_value=100,
        value=10,
        key="twin_pollution",
    )

    st.caption(
        "Habitat and pollution values are illustrative user inputs, "
        "not measured regional pollution or habitat-condition data."
    )

    # --------------------------------------------------
    # 3. CALCULATE BASELINE AND SELECTED SCENARIO
    # --------------------------------------------------
    now = ocean_risk_score(base, hab, pol)

    then = ocean_future_scenario(
        base,
        warm,
        hab,
        pol,
    )

    if now is None or then is None:
        st.error("The scenario could not be calculated. Check the model inputs.")
        return

    st.divider()
    st.subheader("Current vs selected scenario")

    x, y, z = st.columns(3)

    x.metric(
        "Baseline priority score",
        f"{now['score']} / 100",
        band(now["score"]),
    )

    y.metric(
        "Scenario priority score",
        f"{then['score']} / 100",
        delta=f"{then['score'] - now['score']:+d} points",
        delta_color="inverse",
    )

    z.metric(
        "Additional warming",
        f"{warm:.2f} °C",
    )

    st.caption(
        "The score is a prototype monitoring-priority indicator. "
        "It is not a probability of ecosystem damage."
    )

    # --------------------------------------------------
    # 4. SCENARIO COMPARISON
    # --------------------------------------------------
    st.divider()
    st.subheader("Scenario comparison")

    scenarios = [
        ("Baseline", 0.0),
        ("Moderate warming", 1.0),
        ("Higher warming", 2.0),
        ("Severe warming", 3.0),
        ("Selected scenario", float(warm)),
    ]

    rows = []

    for name, warming in scenarios:
        result = ocean_future_scenario(
            base,
            warming,
            hab,
            pol,
        )

        rows.append({
            "Scenario": name,
            "Extra warming (°C)": warming,
            "Priority score": result["score"],
            "Priority band": band(result["score"]),
        })

    scenario_df = pd.DataFrame(rows)

    st.dataframe(
        scenario_df,
        hide_index=True,
        width="stretch",
    )

    # --------------------------------------------------
    # 5. WARMING SENSITIVITY CHART
    # --------------------------------------------------
    st.divider()
    st.subheader("How warming changes the score")

    sweep = pd.DataFrame({
        "Additional warming (°C)": [
            i / 4 for i in range(17)
        ]
    })

    sweep["Priority score"] = [
        ocean_future_scenario(
            base,
            warming,
            hab,
            pol,
        )["score"]
        for warming in sweep["Additional warming (°C)"]
    ]

    fig = px.line(
        sweep,
        x="Additional warming (°C)",
        y="Priority score",
        markers=True,
        title="Illustrative warming sensitivity",
    )

    st.plotly_chart(
        style(fig),
        width="stretch",
    )

    # --------------------------------------------------
    # 6. SCORE CONTRIBUTIONS
    # --------------------------------------------------
    st.divider()
    st.subheader("What contributes to the score?")

    component_result = ocean_risk_score(
        min(base + warm, 15),
        hab,
        pol,
    )

    components = component_result.get("components", {})

    if components:
        component_df = pd.DataFrame({
            "Indicator": list(components.keys()),
            "Contribution": list(components.values()),
        })

        fig_components = px.bar(
            component_df,
            x="Indicator",
            y="Contribution",
            title="Scenario monitoring-priority contributions",
        )

        st.plotly_chart(
            style(fig_components),
            width="stretch",
        )

    else:
        st.info(
            "Individual score contributions are not exposed by the "
            "current AI model. The overall scenario score is available."
        )

    # --------------------------------------------------
    # 7. SCIENTIFIC LIMITATIONS
    # --------------------------------------------------
    st.divider()

    st.info(
        "Interpretation: a higher score indicates a higher monitoring "
        "priority under the selected assumptions. Real-world ecosystem "
        "outcomes require validated observations, ecological models, "
        "and field assessment. This simulator does not forecast actual "
        "future ocean conditions."
    )



def page_warning():
    head("warning")

    st.subheader("Coastal Early Warning Centre")
    st.caption(
        "Monitor coral heat stress and temperature anomalies using "
        "NOAA Coral Reef Watch indicators."
    )

    # --------------------------------------------------
    # 1. LOAD NOAA DATA
    # --------------------------------------------------
    res = load("noaa")

    if not res:
        st.warning(
            "NOAA data are currently unavailable. "
            "This does not mean that environmental risk is absent."
        )
        return

    passport(res)

    dhw = latest(res["df"], "CRW_DHW")
    anom = latest(res["df"], "CRW_SSTANOMALY")

    # --------------------------------------------------
    # 2. CLASSIFY CORAL HEAT STRESS
    # --------------------------------------------------
    if dhw is None:
        alert_level = "Data unavailable"
        severity = "unknown"
        description = (
            "The latest Degree Heating Weeks value is unavailable. "
            "Risk cannot be assessed from this indicator."
        )
        action = (
            "Check the NOAA data source and retry when observations "
            "become available."
        )

    elif dhw >= 8:
        alert_level = "Alert Level 2 range"
        severity = "critical"
        description = (
            "DHW is 8 °C-weeks or higher, within NOAA's Alert Level 2 "
            "heat-stress threshold range."
        )
        action = (
            "Prioritise coral reef monitoring. Coordinate with relevant "
            "marine conservation authorities and check official NOAA "
            "and local advisories."
        )

    elif dhw >= 4:
        alert_level = "Alert Level 1 range"
        severity = "warning"
        description = (
            "DHW is between 4 and 8 °C-weeks, within NOAA's Alert Level 1 "
            "heat-stress threshold range."
        )
        action = (
            "Increase coral reef observation frequency and review "
            "local monitoring reports for signs of bleaching."
        )

    else:
        alert_level = "Below Alert Level 1 threshold"
        severity = "normal"
        description = (
            "DHW is below 4 °C-weeks. This is below the NOAA Alert "
            "Level 1 threshold, not proof that the reef is risk-free."
        )
        action = (
            "Continue routine monitoring and watch for changes in "
            "sea surface temperature and coral condition."
        )

    # --------------------------------------------------
    # 3. MAIN ALERT DISPLAY
    # --------------------------------------------------
    st.divider()
    st.subheader("Coral heat-stress assessment")

    if severity == "critical":
        st.error(f"CRITICAL MONITORING PRIORITY — {alert_level}")

    elif severity == "warning":
        st.warning(f"INCREASED MONITORING — {alert_level}")

    elif severity == "normal":
        st.success(f"BELOW THRESHOLD — {alert_level}")

    else:
        st.info(f"ASSESSMENT UNAVAILABLE — {alert_level}")

    st.write(description)

    st.metric(
        "Latest Degree Heating Weeks",
        fmt(dhw, "°C-weeks"),
    )

    st.caption(
        "NOAA Coral Reef Watch uses 4 and 8 °C-weeks as Alert Level 1 "
        "and Alert Level 2 heat-stress thresholds. These threshold "
        "ranges do not mean this dashboard has issued an official alert."
    )

    # --------------------------------------------------
    # 4. TEMPERATURE ANOMALY
    # --------------------------------------------------
    st.divider()
    st.subheader("Sea surface temperature anomaly")

    if anom is None:
        st.info(
            "Temperature anomaly is unavailable. "
            "No temperature-based assessment can be calculated."
        )
    else:
        col1, col2 = st.columns(2)

        col1.metric(
            "Latest temperature anomaly",
            fmt(anom, "°C"),
        )

        risk = ocean_risk_score(anom)

        if risk:
            col2.metric(
                "Prototype monitoring priority",
                f"{risk['score']} / 100",
                band(risk["score"]),
            )

            st.caption(
                "This is a prototype temperature-only screening score, "
                "not a validated ecological risk prediction."
            )

    # --------------------------------------------------
    # 5. RECOMMENDED MONITORING ACTIONS
    # --------------------------------------------------
    st.divider()
    st.subheader("Recommended monitoring actions")

    if severity == "critical":
        st.error(action)

    elif severity == "warning":
        st.warning(action)

    elif severity == "normal":
        st.info(action)

    else:
        st.info(action)

    st.markdown(
        """
        **Suggested monitoring checklist**

        - Review the latest NOAA coral heat-stress observations.
        - Check local reef monitoring and bleaching reports.
        - Record field observations with dates and locations.
        - Share verified concerns with relevant conservation authorities.
        - Avoid treating missing observations as evidence of no risk.
        """
    )

    # --------------------------------------------------
    # 6. DATA LIMITATIONS
    # --------------------------------------------------
    st.divider()
    st.subheader("Understanding this assessment")

    st.caption(
        "This dashboard uses NOAA satellite-derived indicators. "
        "The selected NOAA pixel does not represent every reef or "
        "location across the selected region. Heat-stress thresholds "
        "are screening indicators, not direct observations of coral "
        "bleaching or mortality."
    )

    st.caption(
        "For official heat-stress products and alerts, consult "
        "NOAA Coral Reef Watch: coralreefwatch.noaa.gov"
    )



def page_pollution():
    head("pollution")

    st.subheader("Coastal Pollution Watch")
    st.caption(
        "Monitor satellite-derived chlorophyll-a observations and "
        "record coastal environmental observations."
    )

    # --------------------------------------------------
    # 1. CHLOROPHYLL-A DATA
    # --------------------------------------------------
    st.divider()
    st.subheader("Satellite water-quality indicator")

    res = load("chl")

    if res:
        passport(res)

        df = res["df"].copy()

        if not df.empty and "chlorophyll" in df.columns:
            df["chlorophyll"] = pd.to_numeric(
                df["chlorophyll"],
                errors="coerce",
            )

            df = df.dropna(subset=["chlorophyll"])

        if not df.empty and "chlorophyll" in df.columns:
            now = latest(df, "chlorophyll")
            med = float(df["chlorophyll"].median())

            a, b, c = st.columns(3)

            a.metric(
                "Latest chlorophyll-a",
                fmt(now, "mg/m³", 3),
            )

            b.metric(
                "Period median",
                fmt(med, "mg/m³", 3),
            )

            if now is None or med <= 0:
                comparison = "Unavailable"
            else:
                comparison = f"{(now / med - 1) * 100:+.1f}%"

            c.metric(
                "Latest vs period median",
                comparison,
            )

            # Historical chlorophyll chart
            st.subheader("Chlorophyll-a trend")

            fig = px.line(
                df,
                x="time",
                y="chlorophyll",
                markers=True,
                labels={
                    "time": "Observation time",
                    "chlorophyll": "Chlorophyll-a (mg/m³)",
                },
                title="Satellite-derived chlorophyll-a observations",
            )

            fig.add_hline(
                y=med,
                line_dash="dash",
                line_color=PAL["pearl"],
                annotation_text="Period median",
                annotation_font_color=PAL["ink"],
            )

            st.plotly_chart(
                style(fig),
                width="stretch",
            )

            st.caption(
                "The median is calculated from the observations "
                "returned for the selected period. It is not a "
                "pollution safety threshold."
            )

        else:
            st.warning(
                "Chlorophyll observations are unavailable or contain "
                "no valid measurements for this period."
            )

    else:
        st.warning(
            "Satellite chlorophyll data are currently unavailable. "
            "You can still record a coastal field observation below."
        )

    # --------------------------------------------------
    # 2. SCIENTIFIC INTERPRETATION
    # --------------------------------------------------
    st.divider()
    st.subheader("Understanding the indicator")

    st.info(
        "Chlorophyll-a is a proxy for phytoplankton abundance. "
        "Higher values can be associated with nutrient enrichment, "
        "sewage or runoff, but can also result from natural blooms "
        "and ocean upwelling. A high value alone does not prove pollution."
    )

    st.caption(
        "Satellite chlorophyll observations are not direct measurements "
        "of plastic waste, chemical contamination, sewage discharge "
        "or water safety."
    )

    # --------------------------------------------------
    # 3. COMMUNITY FIELD OBSERVATION FORM
    # --------------------------------------------------
    st.divider()
    st.subheader("Coastal field observation")

    st.write(
        "Record an observation made by a community member, student, "
        "researcher or coastal monitoring volunteer."
    )

    st.caption(
        "Reports are unverified observations. Do not enter personal "
        "contact details or sensitive information."
    )

    with st.form("pollution_observation_form"):

        location = st.text_input(
            "Observation location",
            placeholder="Example: Rameswaram coastal area",
        )

        observation_date = st.date_input(
            "Observation date",
        )

        category = st.selectbox(
            "Observation category",
            [
                "Plastic or solid waste",
                "Possible sewage discharge",
                "Unusual water colour",
                "Oil-like surface film",
                "Dead fish or marine animals",
                "Unusual algal bloom",
                "Other coastal observation",
            ],
        )

        description = st.text_area(
            "Describe what you observed",
            placeholder=(
                "Describe the visible observation, approximate extent "
                "and any relevant details. Avoid guessing the cause."
            ),
        )

        submitted = st.form_submit_button(
            "Record observation",
            width="stretch",
        )

    if submitted:

        if not location.strip() or not description.strip():
            st.error(
                "Please enter both the observation location "
                "and description."
            )

        else:
            st.session_state.setdefault(
                "neythal_pollution_reports",
                [],
            )

            report = {
                "Location": location.strip(),
                "Observation date": str(observation_date),
                "Category": category,
                "Description": description.strip(),
                "Verification status": "Unverified community observation",
            }

            st.session_state["neythal_pollution_reports"].append(
                report
            )

            st.success(
                "Observation recorded in this session. "
                "It has not been independently verified or sent to authorities."
            )

    # --------------------------------------------------
    # 4. DISPLAY RECORDED OBSERVATIONS
    # --------------------------------------------------
    st.divider()
    st.subheader("Recorded community observations")

    reports = st.session_state.get(
        "neythal_pollution_reports",
        [],
    )

    if reports:

        reports_df = pd.DataFrame(reports)

        st.metric(
            "Observations recorded in this session",
            len(reports),
        )

        st.dataframe(
            reports_df,
            hide_index=True,
            width="stretch",
        )

        csv = reports_df.to_csv(index=False).encode("utf-8")

        st.download_button(
            "Download observation reports (CSV)",
            data=csv,
            file_name="neythal_coastal_observations.csv",
            mime="text/csv",
            width="stretch",
        )

    else:
        st.info(
            "No community observations have been recorded in this session."
        )

    # --------------------------------------------------
    # 5. REPORTING AND VERIFICATION GUIDANCE
    # --------------------------------------------------
    st.divider()
    st.subheader("Verification and responsible reporting")

    st.markdown(
        """
        1. Record the date and approximate location of the observation.
        2. Describe only what was directly observed.
        3. Where safe and appropriate, collect supporting photographs
           without entering hazardous areas.
        4. Seek independent verification from qualified monitoring
           organisations or relevant authorities.
        5. Do not treat an unverified report as a confirmed pollution event.
        """
    )

    st.warning(
        "NEYTHAL currently stores community observations only in the "
        "active application session. Reports may disappear when the "
        "session resets. Permanent storage, authentication, moderation "
        "and authority notification are not yet implemented."
    )

    # ---------------- AI environmental intelligence ----------------
    st.divider()
    st.subheader("AI Environmental Intelligence")
    st.caption(
        "Explainable analysis combining NOAA temperature observations "
        "and NASA satellite chlorophyll indicators."
    )

    noaa_data = load("noaa")

    try:
        report = analyse_region(
            region.key,
            noaa_data=noaa_data,
            chlorophyll_data=res
        )
    except ValueError as exc:
        st.error(f"AI analysis could not be completed: {exc}")
        return

    risk = report["risk_assessment"]
    anomaly = report["chlorophyll_analysis"]["anomaly_analysis"]
    alert = report["alert"]

    # Risk assessment
    st.markdown("#### Environmental monitoring priority")

    if risk is not None:
        col1, col2, col3 = st.columns(3)

        col1.metric("Risk score", f"{risk['score']}/100")
        col2.metric("Risk coverage", f"{risk['coverage_percent']}%")
        col3.metric("Assessment", risk["score_status"].title())

        st.caption(
            "This is a prototype screening score, not a validated "
            "prediction of ecological damage."
        )
    else:
        st.warning(report["risk_message"])

    # Chlorophyll anomaly
    st.markdown("#### Chlorophyll anomaly detection")

    if anomaly["status"] == "available":
        col1, col2, col3 = st.columns(3)

        col1.metric(
            "Anomaly detected",
            "Yes" if anomaly["anomaly_detected"] else "No"
        )
        col2.metric("Severity", anomaly["severity"])
        col3.metric(
            "Latest value",
            f"{anomaly['latest_value']} mg/m³"
        )

        st.write(anomaly["explanation"])

    else:
        st.info(anomaly["message"])

    # Alert explanation
    st.markdown("#### Environmental alert")

    if alert is not None:
        st.markdown(f"**Alert level: {alert['alert_level']}**")
        st.write(alert["explanation"])

        if alert["requires_attention"]:
            st.warning("Further expert assessment is recommended.")
        else:
            st.info("Continue monitoring available observations.")

    else:
        st.info(
            "No alert generated because a valid NOAA temperature "
            "anomaly was unavailable."
        )

    # Data provenance
    st.markdown("#### Data provenance")

    for source_name, metadata in report["metadata"].items():
        if metadata:
            synthetic = metadata.get("synthetic", False)
            source_type = "Synthetic demo data" if synthetic else "Live source"

            st.write(
                f"**{source_name.upper()}** — "
                f"{metadata.get('Source', 'Unknown source')} "
                f"({source_type})"
            )

    # Limitations
    with st.expander("Scientific limitations and methodology"):
        for limitation in report["limitations"]:
            st.write(f"• {limitation}")

        if risk is not None:
            st.write(risk["interpretation"])
            st.write(risk["limitation"])

# ---------------- page rendering ----------------


with st.container(key=f"page_{page}"):
    {"home": page_home, "overview": page_overview, "climate": page_climate, "life": page_life,
     "habitat": page_habitat, "energy": page_energy, "carbon": page_carbon, "twin": page_twin,
     "warning": page_warning, "pollution": page_pollution}[page]()
    st.markdown('<div class="foot">Neythal is a prototype decision-support tool, not an operational '
                'monitoring system.</div>', unsafe_allow_html=True)
