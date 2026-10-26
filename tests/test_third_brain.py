import pytest

from src.brain.naive_engine import NaiveStateEngine
from src.brain.third_brain import BehavioralKNNBrain


def test_knn_distinguishes_strained_and_steady_checkins():
    brain = BehavioralKNNBrain()

    strained = brain.assess(
        {
            "sleep_hours": 3,
            "energy": 2,
            "stress": 9,
            "mood": "Very low",
            "hour": 22,
            "day": "Monday",
        }
    )
    steady = brain.assess(
        {
            "sleep_hours": 8,
            "energy": 9,
            "stress": 1,
            "mood": "Very good",
            "hour": 10,
            "day": "Friday",
        }
    )

    assert strained["risk_level"] == "high"
    assert strained["risk_score"] > steady["risk_score"]
    assert steady["risk_level"] == "low"


def test_knn_rejects_invalid_wellness_inputs():
    brain = BehavioralKNNBrain()

    with pytest.raises(ValueError, match="sleep_hours"):
        brain.assess(
            {
                "sleep_hours": 30,
                "energy": 5,
                "stress": 5,
                "mood": "Neutral",
                "hour": 12,
                "day": "Monday",
            }
        )


def test_naive_model_bridges_all_three_brains_and_tracks_risk_trend():
    naive = NaiveStateEngine()
    naive.update(
        "TWIN_BRIDGE_TEST",
        {"liquid_balance_zar": 1000.0, "emergency_pocket_zar": 300.0},
    )
    first_assessment = naive.record_behavioral_assessment(
        "TWIN_BRIDGE_TEST",
        {"risk_level": "moderate", "risk_score": 0.5, "recommendation": "Review spending."},
    )
    naive.update("TWIN_BRIDGE_TEST", {"liquid_balance_zar": 950.0})
    bridge = naive.integrate_brain_signals(
        "TWIN_BRIDGE_TEST",
        {"analytical_score": 0.8},
        {"anomaly_severity": 0.4},
    )

    assert first_assessment["risk_trend"] == "new"
    assert bridge["third_risk_score"] == 0.5
    assert bridge["combined_risk_score"] == 0.35
    assert bridge["decision_pressure"] == 0.5
    assert naive.get("TWIN_BRIDGE_TEST")["liquid_balance_zar"] == 950.0
    assert len(naive.get("TWIN_BRIDGE_TEST")["behavioral_history"]) == 1
