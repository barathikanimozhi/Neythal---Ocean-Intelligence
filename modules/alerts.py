
"""Neythal Early Warning Centre.

Converts ocean-risk scores and environmental anomaly evidence
into understandable, explainable warning alerts.
"""

ALERT_LEVELS = [
    (25, "Low"),
    (50, "Moderate"),
    (75, "High"),
    (100, "Critical"),
]


def classify_risk(score):
    """Classify a risk score between 0 and 100."""

    if isinstance(score, bool) or not isinstance(score, (int, float)):
        raise ValueError("Risk score must be a number.")

    if not 0 <= score <= 100:
        raise ValueError("Risk score must be between 0 and 100.")

    if score <= 25:
        return "Low"
    elif score <= 50:
        return "Moderate"
    elif score <= 75:
        return "High"
    else:
        return "Critical"


def generate_alert(score, region="Unknown region", anomaly_evidence=None):
    """
    Generate an explainable environmental warning.

    Risk classification remains independent of anomaly detection.
    Anomaly evidence adds context but does not change the risk score.
    """

    level = classify_risk(score)

    messages = {
        "Low": "Ocean conditions are relatively stable.",
        "Moderate": (
            "Some environmental stress is detected. "
            "Continue monitoring."
        ),
        "High": (
            "Significant environmental stress detected. "
            "Further assessment is recommended."
        ),
        "Critical": (
            "Very high environmental risk detected. "
            "Prompt expert assessment is recommended."
        ),
    }

    evidence_status = "not_provided"
    anomaly_detected = None
    explanation = messages[level]

    if anomaly_evidence is not None:
        evidence_status = anomaly_evidence.get("status", "unavailable")

        if evidence_status == "available":
            anomaly_detected = anomaly_evidence.get(
                "anomaly_detected", False
            )

            if anomaly_detected:
                explanation += (
                    " Historical analysis also detected an unusual "
                    "increase in chlorophyll-a, indicating increased "
                    "algal biomass."
                )
            else:
                explanation += (
                    " No unusual chlorophyll-a increase was detected "
                    "in the available historical observations."
                )

        elif evidence_status == "insufficient_data":
            explanation += (
                " Historical chlorophyll evidence is insufficient "
                "for anomaly assessment."
            )

        else:
            evidence_status = "unavailable"
            explanation += (
                " Chlorophyll anomaly evidence is unavailable."
            )

    return {
        "region": region,
        "risk_score": round(float(score), 2),
        "alert_level": level,
        "message": messages[level],
        "explanation": explanation,
        "anomaly_evidence_status": evidence_status,
        "chlorophyll_anomaly_detected": anomaly_detected,
        "requires_attention": level in ("High", "Critical"),
        "limitation": (
            "An environmental anomaly is an unusual observation, "
            "not proof of pollution or ecological damage."
        ),
    }
