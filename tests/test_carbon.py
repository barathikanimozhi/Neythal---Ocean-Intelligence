
import os
import sys
import math
from modules.carbon import compare_carbon_scenarios

sys.path.insert(
    0,
    os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
)

from modules.carbon import (
    blue_carbon_estimate,
    tc_to_tco2e
)


def raises(fn, *args):
    try:
        fn(*args)
    except ValueError:
        return True
    return False


def test_normal_carbon_estimate():
    assert blue_carbon_estimate(10, 1, 5) == 50


def test_zero_area():
    assert blue_carbon_estimate(0, 2, 10) == 0


def test_zero_annual_rate():
    assert blue_carbon_estimate(10, 0, 5) == 0


def test_carbon_conversion():
    assert math.isclose(
        tc_to_tco2e(1),
        44 / 12
    )


def test_invalid_inputs():
    assert raises(blue_carbon_estimate, -1, 1, 5)
    assert raises(blue_carbon_estimate, 10, -1, 5)
    assert raises(blue_carbon_estimate, 10, 1, 0)
    assert raises(blue_carbon_estimate, True, 1, 5)
    assert raises(tc_to_tco2e, -1)
    assert raises(tc_to_tco2e, float("nan"))


if __name__ == "__main__":
    tests = [
        value for name, value in globals().items()
        if name.startswith("test_") and callable(value)
    ]

    for test in tests:
        test()

    print(f"All {len(tests)} carbon tests passed!")


def test_carbon_scenario_ranking():
    scenarios = [
        {
            "name": "Mangroves",
            "area_hectares": 10,
            "annual_rate": 1.5,
            "years": 10,
            "unit": "tC"
        },
        {
            "name": "Seagrass",
            "area_hectares": 15,
            "annual_rate": 1.2,
            "years": 10,
            "unit": "tC"
        }
    ]

    result = compare_carbon_scenarios(scenarios)

    assert result["best_scenario"] == "Seagrass"
    assert result["lowest_scenario"] == "Mangroves"
    assert result["difference"] == 30
    assert result["scenarios"][0]["rank"] == 1


def test_carbon_scenario_empty_input():
    assert raises(compare_carbon_scenarios, [])


def test_carbon_scenario_duplicate_names():
    scenarios = [
        {"name": "A", "area_hectares": 1,
         "annual_rate": 1, "years": 5, "unit": "tC"},
        {"name": "A", "area_hectares": 2,
         "annual_rate": 1, "years": 5, "unit": "tC"}
    ]

    assert raises(compare_carbon_scenarios, scenarios)


def test_carbon_scenario_mixed_units():
    scenarios = [
        {"name": "A", "area_hectares": 1,
         "annual_rate": 1, "years": 5, "unit": "tC"},
        {"name": "B", "area_hectares": 2,
         "annual_rate": 1, "years": 5, "unit": "tCO2e"}
    ]

    assert raises(compare_carbon_scenarios, scenarios)


def test_carbon_scenario_invalid_unit():
    scenarios = [
        {"name": "A", "area_hectares": 1,
         "annual_rate": 1, "years": 5, "unit": "kg"}
    ]

    assert raises(compare_carbon_scenarios, scenarios)
