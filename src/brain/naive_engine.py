'''Naïve state engine for the Financial Digital Twin.

This lightweight component holds the most recent observable snapshot of a twin
(e.g., balance, timestamp). It is deliberately simple – no ML inference – and
serves as a baseline for safety checks, fast look‑ups, and explainability.
'''

from datetime import datetime
from typing import Any, Dict, Optional

class NaiveStateEngine:
    """Store and retrieve the last known state for each twin.

    The engine keeps an in‑memory dictionary keyed by ``twin_id``. Because the
    data is tiny (a few scalar fields) this is sufficient for the demo and does
    not require persistence on disk.
    """

    def __init__(self) -> None:
        self._store: Dict[str, Dict[str, Any]] = {}

    def update(self, twin_id: str, twin_state: Any) -> None:
        """Persist a shallow snapshot of *twin_state*.

        ``twin_state`` is expected to be a ``DigitalTwinState`` (or a dict with
        matching attribute names). Only the fields relevant for a quick sanity
        check are stored.
        """
        if hasattr(twin_state, "model_dump"):
            data = twin_state.model_dump()
        elif hasattr(twin_state, "dict"):
            data = twin_state.dict()
        else:
            data = dict(twin_state)
        previous = self._store.get(twin_id, {})
        snapshot = {
            "liquid_balance_zar": data.get("liquid_balance_zar"),
            "emergency_pocket_zar": data.get("emergency_pocket_zar"),
            "timestamp": datetime.utcnow().isoformat() + "Z",
        }
        for key in ("behavioral_assessment", "behavioral_history", "brain_bridge"):
            if key in previous:
                snapshot[key] = previous[key]
        self._store[twin_id] = snapshot

    def record_behavioral_assessment(
        self, twin_id: str, assessment: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Store risk summaries only, never the raw wellness check-in."""
        snapshot = self._store.setdefault(twin_id, {})
        history = snapshot.setdefault("behavioral_history", [])
        previous_score = history[-1]["risk_score"] if history else None
        score = float(assessment["risk_score"])
        if previous_score is None:
            trend = "new"
        elif score - previous_score >= 0.15:
            trend = "rising"
        elif previous_score - score >= 0.15:
            trend = "improving"
        else:
            trend = "stable"

        timestamp = datetime.utcnow().isoformat() + "Z"
        summary = {
            **assessment,
            "risk_trend": trend,
            "timestamp": timestamp,
        }
        history.append(
            {
                "risk_level": assessment["risk_level"],
                "risk_score": score,
                "timestamp": timestamp,
            }
        )
        snapshot["behavioral_history"] = history[-30:]
        snapshot["behavioral_assessment"] = summary
        return summary

    def integrate_brain_signals(
        self,
        twin_id: str,
        left_signal: Any,
        right_signal: Any,
        third_brain_assessment: Optional[Dict[str, Any]] = None,
    ) -> Dict[str, Any]:
        """Bridge left, right, and KNN signals into one executive risk snapshot."""
        left_data = self._signal_data(left_signal)
        right_data = self._signal_data(right_signal)
        if third_brain_assessment is not None:
            third_assessment = self.record_behavioral_assessment(
                twin_id, third_brain_assessment
            )
        else:
            third_assessment = self.get(twin_id).get("behavioral_assessment")

        left_risk = 1.0 - float(left_data.get("analytical_score", 0.5))
        right_risk = float(right_data.get("anomaly_severity", 0.0))
        if third_assessment:
            third_risk = float(third_assessment["risk_score"])
            combined_risk = 0.4 * left_risk + 0.3 * right_risk + 0.3 * third_risk
        else:
            third_risk = None
            combined_risk = 0.6 * left_risk + 0.4 * right_risk
        decision_pressure = max(
            left_risk,
            right_risk,
            third_risk if third_risk is not None else 0.0,
        )

        bridge = {
            "left_risk_score": round(left_risk, 3),
            "right_risk_score": round(right_risk, 3),
            "third_risk_score": (
                round(third_risk, 3) if third_risk is not None else None
            ),
            "combined_risk_score": round(combined_risk, 3),
            "decision_pressure": round(decision_pressure, 3),
            "behavioral_assessment": third_assessment,
        }
        snapshot = self._store.setdefault(twin_id, {})
        snapshot["brain_bridge"] = bridge
        return bridge

    @staticmethod
    def _signal_data(signal: Any) -> Dict[str, Any]:
        if hasattr(signal, "model_dump"):
            return signal.model_dump()
        if hasattr(signal, "dict"):
            return signal.dict()
        if isinstance(signal, dict):
            return signal
        raise TypeError("Brain signals must be model objects or dictionaries.")

    def get(self, twin_id: str) -> Dict[str, Any]:
        """Return the stored snapshot or an empty dict if none exists."""
        return self._store.get(twin_id, {})

    def delete(self, twin_id: str) -> None:
        """Forget all in-memory state and behavior summaries for a twin."""
        self._store.pop(twin_id, None)

# Module‑level singleton for easy import throughout the project
naive_engine = NaiveStateEngine()
