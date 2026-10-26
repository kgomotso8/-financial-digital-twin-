from uuid import uuid4

from fastapi.testclient import TestClient

from src.api.main import DB, app
from src.brain.naive_engine import naive_engine
from src.db.persistent_store import delete_twin


def test_think_endpoint_accepts_wellness_checkin_and_bridges_brains():
    twin_id = f"TEST_WELLNESS_{uuid4().hex}"
    payload = {
        "fixed_obligations_due": 0,
        "days_to_debit": 7,
        "language": "English",
        "wellness_data": {
            "sleep_hours": 3,
            "energy": 2,
            "stress": 9,
            "mood": "Very low",
            "hour": 22,
            "day": "Monday",
        },
    }

    try:
        with TestClient(app) as client:
            response = client.post(
                f"/api/v1/twin/{twin_id}/think",
                json=payload,
            )

        assert response.status_code == 200, response.text
        decision = response.json()
        assert decision["behavioral_risk_level"] == "high"
        assert decision["decision_action"] == "CASH_PRESERVATION_LOCK"
        assert decision["recommended_sweep_zar"] == 0.0
        assert "[NAIVE BRIDGE]" in decision["inner_monologue"]
        assert naive_engine.get(twin_id)["brain_bridge"]["third_risk_score"] is not None
    finally:
        delete_twin(twin_id)
        naive_engine.delete(twin_id)
        DB["twins"].pop(twin_id, None)
        DB["transactions"].pop(twin_id, None)
