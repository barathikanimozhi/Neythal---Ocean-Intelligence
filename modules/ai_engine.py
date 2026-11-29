
"""NEYTHAL AI Engine.

Coordinates explainable environmental indicator analysis.
Uses data supplied by the caller; does not make duplicate API requests.
"""

import math

from .alerts import generate_alert
from .models_ai import ocean_risk_score
from .pollution import analyse_chlorophyll, detect_chlorophyll_anomaly
from .regions import REGIONS


def _valid_number(value):
    """Check whether a value is a finite numeric observation."""
    return (
        not isinstance(value, bool)
        and isinstance(value, (int, float))
        and math.isfinite(value)
    )


def _latest_value(data, column):
    """Extract the latest valid numeric value from a time series."""
    if not isinstance(data, dict):
        return None

    df = data.get("df")

    if df is None or column not in df.columns:
        return None

    if "time" in df.columns:
        df = df.sort_values("time")

    for value in reversed(df[column].tolist()):
        if _valid_number(value):
            return float(value)

    return None


def _analyse_chlorophyll(data):
    """Summarise chlorophyll observations and detect anomalies."""
    unavailable = {
        "status": "unavailable",
        "message": "Chlorophyll data is unavailable.",
    }

    if not isinstance(data, dict):
        return unavailable

    df = data.get("df")

    if df is None or "chlorophyll" not in df.columns:
        return unavailable

    if "time" in df.columns:
        df = df.sort_values("time")

    values = df["chlorophyll"].tolist()
    summary = analyse_chlorophyll(values)

    if "time" in df.columns:
        observations = [
            {"time": row.time, "chlorophyll": row.chlorophyll}
            for row in df[["time", "chlorophyll"]].itertuples(index=False)
        ]
    else:
        observations = values

    anomaly = detect_chlorophyll_anomaly(observations)

    return {
        **summary,
        "anomaly_analysis": anomaly,
        "metadata": data.get("meta", {}),
    }


def analyse_region(region_key, noaa_data=None, chlorophyll_data=None):
    """
    Generate an explainable environmental intelligence report.

    Data must be supplied by the caller, allowing dashboards to reuse
    cached observations without making duplicate network requests.
    """

    # Validate the requested region explicitly.
    region = REGIONS.get(region_key)

    if region is None:
        raise ValueError(f"Unknown region: {region_key}")

    if not region.enabled:
        raise ValueError(f"Region is not enabled: {region.name}")

    # Analyse the latest NOAA sea-surface temperature anomaly.
    sst_anomaly = _latest_value(
        noaa_data, "CRW_SSTANOMALY"
    )

    risk = None
    alert = None
    risk_status = "unavailable"

    if sst_anomaly is not None:
        try:
            risk = ocean_risk_score(sst_anomaly)
            risk_status = "available" if risk else "unavailable"

        except ValueError as exc:
            risk_status = "invalid_data"
            risk_message = str(exc)
        else:
            risk_message = None
    else:
        risk_message = "No valid NOAA SST anomaly observation."

    # Analyse NASA chlorophyll observations independently.
    chlorophyll = _analyse_chlorophyll(chlorophyll_data)

    # Generate an alert only when a valid risk score exists.
    if risk is not None:
        alert = generate_alert(
            risk["score"],
            region=region.name,
            anomaly_evidence=chlorophyll.get("anomaly_analysis"),
        )

    # Preserve source metadata and provenance.
    metadata = {
        "noaa": (
            noaa_data.get("meta", {})
            if isinstance(noaa_data, dict) else {}
        ),
        "chlorophyll": chlorophyll.get("metadata", {}),
    }

    available_sources = [
        name for name, meta in metadata.items()
        if meta
    ]

    synthetic_sources = [
        name for name, meta in metadata.items()
        if meta.get("synthetic") is True
    ]

    if risk is not None or chlorophyll["status"] == "available":
        overall_status = (
            "available"
            if risk is not None and chlorophyll["status"] == "available"
            else "partial"
        )
    else:
        overall_status = "unavailable"

    return {
        "region": {
            "key": region.key,
            "name": region.name,
        },
        "status": overall_status,
        "risk_status": risk_status,
        "risk_message": risk_message,
        "sst_anomaly_c": sst_anomaly,
        "risk_assessment": risk,
        "chlorophyll_analysis": chlorophyll,
        "alert": alert,
        "data_sources": available_sources,
        "synthetic_sources": synthetic_sources,
        "metadata": metadata,
        "limitations": [
            "The risk score is a prototype screening index, not a validated ecological damage prediction.",
            "Chlorophyll anomalies indicate unusual algal biomass, not proof of pollution.",
            "Missing indicators are not treated as zero.",
            "A single NOAA pixel does not represent the entire coastal region.",
        ],
    }
