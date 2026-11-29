
"""Pollution Watch: preliminary water-quality indicator analysis.

Chlorophyll-a is an indicator of algal biomass, not a direct
measurement of pollution or water toxicity.
"""

import math
import statistics

from .data_sources import fetch_chlorophyll


def _clean_chlorophyll(values):
    """Return valid positive chlorophyll-a measurements."""
    clean = []

    if values is None:
        return clean

    for value in values:
        if isinstance(value, bool):
            continue

        if not isinstance(value, (int, float)):
            continue

        if not math.isfinite(value) or value <= 0:
            continue

        clean.append(float(value))

    return clean


def analyse_chlorophyll(values):
    """Summarise valid chlorophyll-a measurements in mg/m³."""
    clean_values = _clean_chlorophyll(values)

    if not clean_values:
        return {
            "status": "unavailable",
            "message": "No valid chlorophyll measurements found."
        }

    average = sum(clean_values) / len(clean_values)

    return {
        "status": "available",
        "measurement_count": len(clean_values),
        "minimum": round(min(clean_values), 4),
        "maximum": round(max(clean_values), 4),
        "average": round(average, 4),
        "unit": "mg/m³",
        "indicator": "Chlorophyll-a (algal biomass)",
        "interpretation": (
            "Elevated chlorophyll-a may indicate increased algal biomass. "
            "Further investigation is needed to identify the cause."
        ),
        "limitation": (
            "This measurement alone cannot establish pollution, "
            "toxicity or the cause of algal growth."
        )
    }


def detect_chlorophyll_anomaly(values):
    """
    Detect an unusually high latest chlorophyll observation.

    Accepts either numeric values or timestamped records containing
    'time' and 'chlorophyll'. Uses a historical median and MAD.
    """
    if values is None:
        values = []

    observations = []

    for item in values:
        if isinstance(item, dict):
            value = item.get("chlorophyll")
            timestamp = item.get("time")
        else:
            value = item
            timestamp = None

        if isinstance(value, bool):
            continue

        if not isinstance(value, (int, float)):
            continue

        if not math.isfinite(value) or value <= 0:
            continue

        observations.append((timestamp, float(value)))

    # Sort timestamped observations so the latest is always last.
    if observations and all(t is not None for t, _ in observations):
        observations.sort(key=lambda item: item[0])

    clean = [value for _, value in observations]

    if len(clean) < 8:
        return {
            "status": "insufficient_data",
            "message": "At least 8 valid observations are required.",
            "measurement_count": len(clean),
            "anomaly_detected": False,
        }

    historical = clean[:-1]
    latest = clean[-1]

    baseline = statistics.median(historical)
    deviations = [abs(value - baseline) for value in historical]
    mad = statistics.median(deviations)

    if mad > 0:
        robust_z = 0.6745 * (latest - baseline) / mad
        anomaly = robust_z >= 3.5
    else:
        robust_z = None
        anomaly = latest >= baseline * 1.5

    severity = (
        "High" if anomaly and robust_z is not None and robust_z >= 5
        else "Moderate" if anomaly
        else "Normal"
    )

    return {
        "status": "available",
        "measurement_count": len(clean),
        "latest_value": round(latest, 4),
        "historical_baseline": round(baseline, 4),
        "median_absolute_deviation": round(mad, 4),
        "robust_z_score": (
            round(robust_z, 3) if robust_z is not None else None
        ),
        "anomaly_detected": anomaly,
        "severity": severity,
        "explanation": (
            "The latest observation is unusually high compared with "
            "historical measurements."
            if anomaly else
            "The latest observation does not cross the anomaly threshold."
        ),
        "limitation": (
            "A chlorophyll anomaly indicates unusual algal biomass. "
            "It does not establish pollution or its cause."
        ),
    }


def analyse_region_chlorophyll(lat, lon):
    """Fetch, summarise and detect anomalies in real chlorophyll data."""
    try:
        data = fetch_chlorophyll(lat, lon)
        df = data["df"].sort_values("time")

        result = analyse_chlorophyll(
            df["chlorophyll"].dropna().tolist()
        )

        result["anomaly_analysis"] = detect_chlorophyll_anomaly(
            [
                {"time": row.time, "chlorophyll": row.chlorophyll}
                for row in df[["time", "chlorophyll"]].itertuples(index=False)
            ]
        )

        result["metadata"] = data["meta"]
        return result

    except Exception as exc:
        return {
            "status": "unavailable",
            "message": str(exc)
        }
