
"""BlueCarbon: illustrative blue-carbon scenario calculations."""

import math

C_TO_CO2E = 44.0 / 12.0


def _validate_number(value, name, minimum=None):
    """Validate numeric inputs."""

    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise ValueError(f"{name} must be a number.")

    if not math.isfinite(value):
        raise ValueError(f"{name} must be finite.")

    if minimum is not None and value < minimum:
        raise ValueError(f"{name} must be at least {minimum}.")

    return float(value)


def blue_carbon_estimate(area_hectares, annual_rate, years):
    """
    Estimate cumulative blue-carbon accumulation.

    Parameters:
    - area_hectares: Ecosystem area in hectares.
    - annual_rate: Annual accumulation rate in either
      tC/ha/year or tCO2e/ha/year.
    - years: Scenario duration in years.

    Returns:
    Estimated cumulative amount in the same unit as annual_rate.

    This is a scenario estimate, not a measured carbon inventory.
    """

    area_hectares = _validate_number(
        area_hectares, "Area", 0
    )

    annual_rate = _validate_number(
        annual_rate, "Annual rate", 0
    )

    years = _validate_number(
        years, "Years", 0
    )

    if years <= 0:
        raise ValueError("Years must be greater than zero.")

    total_carbon = area_hectares * annual_rate * years

    return round(total_carbon, 4)


def tc_to_tco2e(tonnes_carbon):
    """
    Convert tonnes of carbon into tonnes of CO2 equivalent.

    Uses the molecular mass ratio 44/12.
    """

    tonnes_carbon = _validate_number(
        tonnes_carbon, "Tonnes of carbon", 0
    )

    return tonnes_carbon * C_TO_CO2E


def compare_carbon_scenarios(scenarios):
    """
    Compare illustrative blue-carbon accumulation scenarios.

    Each scenario must contain:
    - name
    - area_hectares
    - annual_rate
    - years
    - unit: "tC" or "tCO2e"

    Returns scenarios ranked by estimated carbon accumulation.
    """

    if not isinstance(scenarios, list) or not scenarios:
        raise ValueError("Scenarios must be a non-empty list.")

    results = []
    names = set()

    for scenario in scenarios:
        if not isinstance(scenario, dict):
            raise ValueError("Each scenario must be a dictionary.")

        name = scenario.get("name")

        if not isinstance(name, str) or not name.strip():
            raise ValueError("Each scenario needs a valid name.")

        if name in names:
            raise ValueError("Scenario names must be unique.")

        names.add(name)

        unit = scenario.get("unit")

        if unit not in ("tC", "tCO2e"):
            raise ValueError("Unit must be 'tC' or 'tCO2e'.")

        estimate = blue_carbon_estimate(
            scenario.get("area_hectares"),
            scenario.get("annual_rate"),
            scenario.get("years")
        )

        results.append({
            "name": name,
            "area_hectares": scenario["area_hectares"],
            "annual_rate": scenario["annual_rate"],
            "years": scenario["years"],
            "unit": unit,
            "estimated_carbon": estimate,
            "explanation": (
                f"{name} estimates {estimate} {unit} "
                f"over {scenario['years']} years."
            )
        })

    units = {result["unit"] for result in results}

    if len(units) > 1:
        raise ValueError(
            "All scenarios must use the same carbon unit."
        )

    results.sort(
        key=lambda item: item["estimated_carbon"],
        reverse=True
    )

    for rank, result in enumerate(results, start=1):
        result["rank"] = rank

    best = results[0]
    worst = results[-1]

    return {
        "status": "success",
        "unit": best["unit"],
        "scenarios": results,
        "best_scenario": best["name"],
        "lowest_scenario": worst["name"],
        "difference": round(
            best["estimated_carbon"] -
            worst["estimated_carbon"], 4
        ),
        "explanation": (
            f"{best['name']} has the highest estimated "
            f"carbon accumulation among the supplied scenarios."
        ),
        "limitations": [
            "These are illustrative scenario estimates, not measured carbon inventories.",
            "Annual accumulation rates are assumed constant over the scenario period.",
            "Actual carbon storage depends on ecosystem condition, soil, "
            "disturbance and other environmental factors."
        ]
    }
