
import pandas as pd
import pytest

from modules.ai_engine import analyse_region


def make_noaa(values):
    return {
        "df": pd.DataFrame({
            "time": pd.date_range(
                "2026-01-01", periods=len(values), freq="D"
            ),
            "CRW_SSTANOMALY": values,
        }),
        "meta": {
            "Source": "Test NOAA data",
            "synthetic": True,
        },
    }


def make_chlorophyll(values):
    return {
        "df": pd.DataFrame({
            "time": pd.date_range(
                "2026-01-01", periods=len(values), freq="8D"
            ),
            "chlorophyll": values,
        }),
        "meta": {
            "Source": "Test NASA data",
            "synthetic": True,
        },
    }


def test_engine_generates_report():
    report = analyse_region(
        "gulf_of_mannar",
        make_noaa([0.5, 0.8, 1.0]),
        make_chlorophyll([1.0] * 8),
    )

    assert report["status"] == "available"
    assert report["risk_assessment"] is not None
    assert report["alert"] is not None


def test_engine_detects_chlorophyll_anomaly():
    values = [1.0] * 9 + [3.0]

    report = analyse_region(
        "gulf_of_mannar",
        make_noaa([0.5, 0.8, 1.0]),
        make_chlorophyll(values),
    )

    anomaly = report["chlorophyll_analysis"]["anomaly_analysis"]

    assert anomaly["status"] == "available"
    assert anomaly["anomaly_detected"] is True
    assert report["alert"]["chlorophyll_anomaly_detected"] is True


def test_missing_noaa_data_does_not_create_alert():
    report = analyse_region(
        "gulf_of_mannar",
        None,
        make_chlorophyll([1.0] * 8),
    )

    assert report["risk_status"] == "unavailable"
    assert report["risk_assessment"] is None
    assert report["alert"] is None
    assert report["status"] == "partial"


def test_missing_chlorophyll_data():
    report = analyse_region(
        "gulf_of_mannar",
        make_noaa([0.5, 0.8, 1.0]),
        None,
    )

    assert report["risk_assessment"] is not None
    assert report["alert"] is not None
    assert report["chlorophyll_analysis"]["status"] == "unavailable"
    assert report["status"] == "partial"


def test_disabled_region_is_rejected(monkeypatch):
    import dataclasses
    from modules import ai_engine
    disabled = dataclasses.replace(ai_engine.REGIONS["palk_bay"], enabled=False)
    monkeypatch.setitem(ai_engine.REGIONS, "palk_bay", disabled)
    with pytest.raises(ValueError, match="not enabled"):
        analyse_region("palk_bay")


def test_unknown_region_is_rejected():
    with pytest.raises(ValueError, match="Unknown region"):
        analyse_region("unknown_region")


def test_synthetic_data_is_identified():
    report = analyse_region(
        "gulf_of_mannar",
        make_noaa([0.5, 0.8, 1.0]),
        make_chlorophyll([1.0] * 8),
    )

    assert "noaa" in report["synthetic_sources"]
    assert "chlorophyll" in report["synthetic_sources"]


def test_missing_indicators_are_not_assumed_zero():
    report = analyse_region(
        "gulf_of_mannar",
        make_noaa([0.5, 0.8, 1.0]),
        None,
    )

    risk = report["risk_assessment"]

    assert risk["score_status"] == "partial"
    assert "habitat" in risk["unavailable_components"]
    assert "pollution" in risk["unavailable_components"]
    assert risk["inputs"]["pollution_pressure"] is None
