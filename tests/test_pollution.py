
import os
import sys

sys.path.insert(
    0,
    os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
)

from modules.pollution import (
    analyse_chlorophyll,
    detect_chlorophyll_anomaly
)


def test_normal_values():
    result = analyse_chlorophyll([0.2, 0.4, 0.6])

    assert result["status"] == "available"
    assert result["average"] == 0.4
    assert result["measurement_count"] == 3


def test_minimum_and_maximum():
    result = analyse_chlorophyll([0.1, 0.5, 1.0])

    assert result["minimum"] == 0.1
    assert result["maximum"] == 1.0


def test_missing_values():
    result = analyse_chlorophyll([None, None])

    assert result["status"] == "unavailable"


def test_empty_values():
    result = analyse_chlorophyll([])

    assert result["status"] == "unavailable"


def test_invalid_values():
    result = analyse_chlorophyll([-1, True, "high", float("nan")])

    assert result["status"] == "unavailable"


def test_scientific_limitation():
    result = analyse_chlorophyll([0.3, 0.5])

    assert "cannot establish pollution" in result["limitation"]


if __name__ == "__main__":
    tests = [
        value for name, value in globals().items()
        if name.startswith("test_") and callable(value)
    ]

    for test in tests:
        test()

    print(f"All {len(tests)} pollution tests passed!")


def test_chlorophyll_anomaly_detected():
    values = [
        0.20, 0.21, 0.19, 0.20,
        0.22, 0.18, 0.21, 1.00
    ]

    result = detect_chlorophyll_anomaly(values)

    assert result["status"] == "available"
    assert result["anomaly_detected"] is True
    assert result["severity"] == "High"


def test_normal_chlorophyll_observation():
    values = [
        0.20, 0.21, 0.19, 0.20,
        0.22, 0.18, 0.21, 0.21
    ]

    result = detect_chlorophyll_anomaly(values)

    assert result["anomaly_detected"] is False
    assert result["severity"] == "Normal"


def test_insufficient_historical_data():
    result = detect_chlorophyll_anomaly(
        [0.2, 0.3, 0.4, 0.5]
    )

    assert result["status"] == "insufficient_data"


def test_zero_mad_anomaly():
    values = [
        0.2, 0.2, 0.2, 0.2,
        0.2, 0.2, 0.2, 0.5
    ]

    result = detect_chlorophyll_anomaly(values)

    assert result["anomaly_detected"] is True


def test_invalid_anomaly_values():
    result = detect_chlorophyll_anomaly(
        [None, True, "high", float("nan"), -1]
    )

    assert result["status"] == "insufficient_data"


def test_anomaly_scientific_limitation():
    values = [
        0.20, 0.21, 0.19, 0.20,
        0.22, 0.18, 0.21, 1.00
    ]

    result = detect_chlorophyll_anomaly(values)

    assert "does not establish pollution" in result["limitation"]


def test_timestamped_observations_are_sorted():
    observations = [
        {"time": "2026-03-24", "chlorophyll": 1.0},
        {"time": "2026-03-01", "chlorophyll": 0.2},
        {"time": "2026-03-08", "chlorophyll": 0.2},
        {"time": "2026-03-15", "chlorophyll": 0.2},
        {"time": "2026-03-17", "chlorophyll": 0.2},
        {"time": "2026-03-19", "chlorophyll": 0.2},
        {"time": "2026-03-21", "chlorophyll": 0.2},
        {"time": "2026-03-22", "chlorophyll": 0.2},
    ]

    result = detect_chlorophyll_anomaly(observations)

    assert result["latest_value"] == 1.0
    assert result["anomaly_detected"] is True


def test_regional_analysis_includes_anomaly(monkeypatch):
    import pandas as pd
    import modules.pollution as pollution

    fake_data = {
        "df": pd.DataFrame({
            "time": pd.date_range("2026-01-01", periods=8, freq="8D"),
            "chlorophyll": [
                0.2, 0.21, 0.19, 0.20,
                0.22, 0.18, 0.21, 1.0
            ]
        }),
        "meta": {"source": "Synthetic test data"}
    }

    monkeypatch.setattr(
        pollution,
        "fetch_chlorophyll",
        lambda lat, lon: fake_data
    )

    result = pollution.analyse_region_chlorophyll(8.9, 79.0)

    assert result["status"] == "available"
    assert result["anomaly_analysis"]["anomaly_detected"] is True
    assert result["metadata"]["source"] == "Synthetic test data"


def test_regional_analysis_handles_insufficient_history(monkeypatch):
    import pandas as pd
    import modules.pollution as pollution

    fake_data = {
        "df": pd.DataFrame({
            "time": pd.date_range("2026-01-01", periods=4, freq="8D"),
            "chlorophyll": [0.2, 0.21, 0.19, 0.20]
        }),
        "meta": {"source": "Synthetic test data"}
    }

    monkeypatch.setattr(
        pollution,
        "fetch_chlorophyll",
        lambda lat, lon: fake_data
    )

    result = pollution.analyse_region_chlorophyll(8.9, 79.0)

    assert result["status"] == "available"
    assert result["anomaly_analysis"]["status"] == "insufficient_data"
