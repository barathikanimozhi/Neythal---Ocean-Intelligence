
import os
import sys
import math

sys.path.insert(
    0,
    os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
)

from modules.energy import energy_estimate


def raises(fn, *args):
    try:
        fn(*args)
    except ValueError:
        return True
    return False


def test_normal_energy_estimate():
    result = energy_estimate(1000, 0.20, 0.35, 30)

    assert result["methane_m3"] == 200
    assert result["gross_energy_kwh"] == 1988
    assert result["electricity_kwh"] == 695.8

    assert math.isclose(
        result["net_usable_electricity_kwh"],
        591.43
    )


def test_zero_parasitic_load():
    result = energy_estimate(1000, 0.20, 0.35, 30, 0)

    assert result["parasitic_energy_kwh"] == 0
    assert result["net_usable_electricity_kwh"] == result["electricity_kwh"]


def test_full_parasitic_load():
    result = energy_estimate(1000, 0.20, 0.35, 30, 1)

    assert result["net_usable_electricity_kwh"] == 0


def test_dashboard_compatibility():
    result = energy_estimate(1000, 0.20, 0.35, 30)

    assert result["electricity_kwh"] == result["gross_electricity_kwh"]
    assert result["average_power_kw"] == result["average_gross_power_kw"]


def test_invalid_inputs():
    assert raises(energy_estimate, -1, 0.2, 0.3, 10)
    assert raises(energy_estimate, 10, -0.2, 0.3, 10)
    assert raises(energy_estimate, 10, 0.2, 1.5, 10)
    assert raises(energy_estimate, 10, 0.2, 0.3, 0)
    assert raises(energy_estimate, 10, 0.2, 0.3, 10, 1.5)
    assert raises(energy_estimate, True, 0.2, 0.3, 10)


if __name__ == "__main__":
    tests = [
        value for name, value in globals().items()
        if name.startswith("test_") and callable(value)
    ]

    for test in tests:
        test()

    print(f"All {len(tests)} energy tests passed!")


def test_compare_energy_scenarios():
    from modules.energy import compare_energy_scenarios

    scenarios = [
        {
            "name": "Low biomass",
            "dry_biomass_kg": 500,
            "methane_yield": 0.15,
            "electrical_efficiency": 0.30,
            "days": 30
        },
        {
            "name": "Medium biomass",
            "dry_biomass_kg": 1000,
            "methane_yield": 0.20,
            "electrical_efficiency": 0.35,
            "days": 30
        },
        {
            "name": "High biomass",
            "dry_biomass_kg": 1500,
            "methane_yield": 0.25,
            "electrical_efficiency": 0.40,
            "days": 30
        }
    ]

    result = compare_energy_scenarios(scenarios)

    assert result["status"] == "available"
    assert result["scenario_count"] == 3
    assert result["best_scenario"] == "High biomass"
    assert result["lowest_scenario"] == "Low biomass"

    ranked = result["ranked_scenarios"]

    assert ranked[0]["rank"] == 1
    assert ranked[1]["rank"] == 2
    assert ranked[2]["rank"] == 3

    assert (
        ranked[0]["net_usable_electricity_kwh"]
        > ranked[1]["net_usable_electricity_kwh"]
        > ranked[2]["net_usable_electricity_kwh"]
    )


def test_compare_energy_scenarios_rejects_empty_input():
    from modules.energy import compare_energy_scenarios

    assert raises(compare_energy_scenarios, [])


def test_compare_energy_scenarios_rejects_duplicate_names():
    from modules.energy import compare_energy_scenarios

    scenarios = [
        {
            "name": "Scenario A",
            "dry_biomass_kg": 100,
            "methane_yield": 0.2,
            "electrical_efficiency": 0.3,
            "days": 10
        },
        {
            "name": "Scenario A",
            "dry_biomass_kg": 200,
            "methane_yield": 0.2,
            "electrical_efficiency": 0.3,
            "days": 10
        }
    ]

    assert raises(compare_energy_scenarios, scenarios)
