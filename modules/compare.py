
"""OceanCompare: explainable environmental comparison across regions."""

import math


def compare_regions(region_a, region_b):
    """
    Compare environmental measurements across two regions.

    Compares available numeric measurements with matching units.
    Identifies differences but does not claim statistical significance
    from single observations.
    """

    if not isinstance(region_a, dict) or not isinstance(region_b, dict):
        raise ValueError("Both regions must be dictionaries.")

    name_a = region_a.get("name")
    name_b = region_b.get("name")

    if not isinstance(name_a, str) or not name_a.strip():
        raise ValueError("Region A must have a valid name.")

    if not isinstance(name_b, str) or not name_b.strip():
        raise ValueError("Region B must have a valid name.")

    if name_a == name_b:
        raise ValueError("Choose two different regions.")

    metrics_a = region_a.get("metrics", {})
    metrics_b = region_b.get("metrics", {})

    if not isinstance(metrics_a, dict) or not isinstance(metrics_b, dict):
        raise ValueError("Region metrics must be dictionaries.")

    results = {}

    common_metrics = set(metrics_a) & set(metrics_b)

    for metric in sorted(common_metrics):
        a = metrics_a[metric]
        b = metrics_b[metric]

        if not isinstance(a, dict) or not isinstance(b, dict):
            continue

        value_a = a.get("value")
        value_b = b.get("value")

        unit_a = a.get("unit")
        unit_b = b.get("unit")

        # Skip missing or invalid measurements.
        if isinstance(value_a, bool) or isinstance(value_b, bool):
            continue

        if not isinstance(value_a, (int, float)):
            continue

        if not isinstance(value_b, (int, float)):
            continue

        if not math.isfinite(value_a) or not math.isfinite(value_b):
            continue

        # Measurements must use the same unit.
        if not isinstance(unit_a, str) or not unit_a.strip():
            continue

        if unit_a != unit_b:
            continue

        signed_difference = value_a - value_b
        absolute_difference = abs(signed_difference)

        if signed_difference > 0:
            higher = name_a
            direction = "region_a_higher"
            interpretation = (
                f"{name_a} has a higher {metric} measurement "
                f"than {name_b}."
            )

        elif signed_difference < 0:
            higher = name_b
            direction = "region_b_higher"
            interpretation = (
                f"{name_b} has a higher {metric} measurement "
                f"than {name_a}."
            )

        else:
            higher = "Equal"
            direction = "equal"
            interpretation = (
                f"Both regions have equal {metric} measurements."
            )

        results[metric] = {
            "region_a_value": value_a,
            "region_b_value": value_b,
            "unit": unit_a,
            "difference": round(absolute_difference, 4),
            "signed_difference": round(signed_difference, 4),
            "difference_direction": direction,
            "higher_value_region": higher,
            "interpretation": interpretation,
            "region_a_source": a.get("source", "Not specified"),
            "region_b_source": b.get("source", "Not specified"),
            "significance_assessment": (
                "Not assessed: multiple observations are required."
            ),
        }

    return {
        "region_a": name_a,
        "region_b": name_b,
        "comparisons": results,
        "synthetic": bool(
            region_a.get("synthetic", False)
            or region_b.get("synthetic", False)
        ),
        "comparison_basis": "Available individual measurements",
        "status": "available" if results else "no comparable metrics",
    }
