"""Prototype model engine. Screening / scenario maths only, not validated science."""
import math

from .energy import energy_estimate, METHANE_KWH_PER_M3   # illustrative energy-content assumption
from .carbon import (
    blue_carbon_estimate,
    tc_to_tco2e,
    C_TO_CO2E
)
RISK_WEIGHTS = {
    "thermal": 0.60,
    "habitat": 0.25,
    "pollution": 0.15,
}

RISK_MAXIMUMS = {
    name: weight * 100
    for name, weight in RISK_WEIGHTS.items()
}

THERMAL_POINTS_PER_C = 25.0
def clip(value, minimum=0, maximum=100):
    return max(minimum, min(maximum, value))


def _num(value, name, lo=None, hi=None):
    """Reject bool, NaN, inf, non-numbers and out-of-range values."""
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise ValueError(f"{name} must be a number.")
    if not math.isfinite(value):
        raise ValueError(f"{name} must be a finite number.")
    if (lo is not None and value < lo) or (hi is not None and value > hi):
        raise ValueError(f"{name} must be between {lo} and {hi}.")
    return float(value)




def ocean_risk_score(sst_anomaly, habitat_pressure=None, pollution_pressure=None):
    """
    Calculate an explainable environmental monitoring-priority score.

    Thermal contribution: 0-60 points
    Habitat contribution: 0-25 points
    Pollution contribution: 0-15 points

    Missing habitat or pollution data is excluded, not treated as zero.
    The score remains an additive screening score, not a normalized score.
    """

    if sst_anomaly is None:
        return None

    # Validate available inputs.
    sst_anomaly = _num(sst_anomaly, "SST anomaly", -15, 15)

    if habitat_pressure is not None:
        habitat_pressure = _num(
            habitat_pressure, "Habitat pressure", 0, 100
        )

    if pollution_pressure is not None:
        pollution_pressure = _num(
            pollution_pressure, "Pollution pressure", 0, 100
        )

    # Calculate thermal contribution.
    thermal = clip(
        max(0, sst_anomaly) * THERMAL_POINTS_PER_C,
        0,
        RISK_MAXIMUMS["thermal"]
    )

    # Calculate other contributions only when data is available.
    habitat = (
        clip(
            habitat_pressure / 100 * RISK_MAXIMUMS["habitat"],
            0,
            RISK_MAXIMUMS["habitat"]
        )
        if habitat_pressure is not None else None
    )

    pollution = (
        clip(
            pollution_pressure / 100 * RISK_MAXIMUMS["pollution"],
            0,
            RISK_MAXIMUMS["pollution"]
        )
        if pollution_pressure is not None else None
    )

    components = {
        "thermal": thermal,
        "habitat": habitat,
        "pollution": pollution,
    }

    available_components = [
        name for name, value in components.items()
        if value is not None
    ]

    unavailable_components = [
        name for name, value in components.items()
        if value is None
    ]

    coverage = sum(
        RISK_WEIGHTS[name] for name in available_components
    ) * 100

    raw_score = sum(
        value for value in components.values()
        if value is not None
    )

    final_score = round(clip(raw_score))

    return {
        "score": final_score,
        "unrounded_score": round(raw_score, 2),

        "thermal_component": round(thermal, 2),
        "habitat_component": (
            round(habitat, 2) if habitat is not None else None
        ),
        "pollution_component": (
            round(pollution, 2) if pollution is not None else None
        ),

        "weights": RISK_WEIGHTS.copy(),
        "maximum_contributions": RISK_MAXIMUMS.copy(),

        "available_components": available_components,
        "unavailable_components": unavailable_components,
        "coverage_percent": round(coverage, 2),
        "score_status": (
            "complete" if not unavailable_components else "partial"
        ),

        "inputs": {
            "sst_anomaly_c": sst_anomaly,
            "habitat_pressure": habitat_pressure,
            "pollution_pressure": pollution_pressure,
        },

        "method": "Weighted additive screening score",
        "interpretation": (
            "The score includes only available environmental indicators. "
            "A partial score must be interpreted with its coverage."
        ),
        "limitation": (
            "Prototype monitoring-priority index, not a validated "
            "ecological damage prediction. Scores with different "
            "coverage levels may not be directly comparable."
        ),
    }



def ocean_future_scenario(
    base_anomaly,
    warming,
    habitat_pressure=None,
    pollution_pressure=None
):
    """
    Calculate a hypothetical future ocean-risk scenario.

    Parameters:
    - base_anomaly: Current SST anomaly in Celsius.
    - warming: Additional hypothetical warming in Celsius.
    - habitat_pressure: Habitat pressure index (0-100).
    - pollution_pressure: Pollution pressure index (0-100).

    Returns:
    - Explainable future risk score and scenario information.

    This is a screening scenario, not a climate forecast.
    """

    # Step 1: Handle missing temperature data
    if base_anomaly is None:
        return None

    # Step 2: Validate inputs
    base_anomaly = _num(
        base_anomaly, "Base anomaly", -15, 15
    )

    warming = _num(
        warming, "Warming", 0, 10
    )

    # Step 3: Calculate hypothetical future anomaly
    raw_future_anomaly = base_anomaly + warming

    # Keep within the supported model range
    future_anomaly = min(raw_future_anomaly, 15)

    # Step 4: Calculate future risk
    result = ocean_risk_score(
        future_anomaly,
        habitat_pressure,
        pollution_pressure
    )

    # Step 5: Add scenario transparency
    result["scenario"] = {
        "base_anomaly_c": base_anomaly,
        "additional_warming_c": warming,
        "scenario_anomaly_c": future_anomaly,
        "uncapped_anomaly_c": raw_future_anomaly,
        "was_capped": raw_future_anomaly > 15,
        "type": "Hypothetical warming scenario"
    }

    result["limitation"] = (
        "Hypothetical screening scenario, not a validated "
        "climate forecast or ecological damage prediction."
    )

    return result