"""KNN wellness-pattern analysis for cautious financial decision support."""

from __future__ import annotations

import math
from typing import Any, Dict, Mapping

import numpy as np
from sklearn.neighbors import KNeighborsClassifier
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler


class BehavioralKNNBrain:
    """Classify a check-in against transparent, synthetic wellness prototypes."""

    MOOD_SCORES = {
        "very low": -2.0,
        "sad": -2.0,
        "low": -1.0,
        "anxious": -1.0,
        "stressed": -1.0,
        "irritable": -1.0,
        "tired": -1.0,
        "neutral": 0.0,
        "okay": 0.0,
        "calm": 1.0,
        "good": 1.0,
        "happy": 2.0,
        "very good": 2.0,
        "great": 2.0,
    }
    DAY_INDEX = {
        "monday": 0,
        "tuesday": 1,
        "wednesday": 2,
        "thursday": 3,
        "friday": 4,
        "saturday": 5,
        "sunday": 6,
    }
    RECOMMENDATIONS = {
        "high": (
            "Your check-in resembles strained patterns. Pause optional purchases "
            "and review upcoming bills before making a non-essential commitment."
        ),
        "moderate": (
            "Your check-in suggests taking extra care. Check your balance and "
            "upcoming obligations before discretionary spending."
        ),
        "low": (
            "Your check-in resembles steadier patterns. Continue using your budget "
            "and the normal financial safety checks."
        ),
    }
    DECISION_TENDENCIES = {
        "high": "Higher chance of impulsive spending or postponing a money task.",
        "moderate": "Some decisions may benefit from an extra review.",
        "low": "No elevated decision-pressure pattern detected by this prototype.",
    }

    def __init__(self) -> None:
        features = []
        labels = []
        profiles = (
            ("high", ((3.0, 2.0, 9.0, -2.0), (4.0, 3.0, 8.0, -1.0), (5.0, 4.0, 7.0, -1.0))),
            ("moderate", ((5.0, 5.0, 6.0, -1.0), (6.0, 5.0, 5.0, 0.0), (6.5, 6.0, 4.0, 0.0))),
            ("low", ((7.0, 7.0, 3.0, 0.0), (8.0, 8.0, 2.0, 1.0), (9.0, 9.0, 1.0, 2.0))),
        )
        for risk_level, wellness_profiles in profiles:
            for sleep_hours, energy, stress, mood_score in wellness_profiles:
                for day in range(7):
                    for hour in (8, 14, 21):
                        features.append(
                            self._encode_features(
                                sleep_hours,
                                energy,
                                stress,
                                mood_score,
                                hour,
                                day,
                            )
                        )
                        labels.append(risk_level)

        self.model = make_pipeline(
            StandardScaler(),
            KNeighborsClassifier(n_neighbors=5, weights="distance"),
        )
        self.model.fit(np.asarray(features, dtype=float), np.asarray(labels))

    @staticmethod
    def _encode_features(
        sleep_hours: float,
        energy: float,
        stress: float,
        mood_score: float,
        hour: int,
        day: int,
    ) -> list[float]:
        hour_angle = 2.0 * math.pi * hour / 24.0
        day_angle = 2.0 * math.pi * day / 7.0
        return [
            sleep_hours,
            energy,
            stress,
            mood_score,
            math.sin(hour_angle),
            math.cos(hour_angle),
            math.sin(day_angle),
            math.cos(day_angle),
        ]

    @classmethod
    def _number(
        cls, data: Mapping[str, Any], field: str, minimum: float, maximum: float
    ) -> float:
        try:
            value = float(data[field])
        except (KeyError, TypeError, ValueError) as exc:
            raise ValueError(f"{field} must be a number between {minimum} and {maximum}.") from exc
        if not math.isfinite(value) or not minimum <= value <= maximum:
            raise ValueError(f"{field} must be between {minimum} and {maximum}.")
        return value

    @classmethod
    def _day_number(cls, day: Any) -> int:
        if isinstance(day, str):
            normalized_day = day.strip().lower()
            if normalized_day in cls.DAY_INDEX:
                return cls.DAY_INDEX[normalized_day]
        if isinstance(day, int) and 0 <= day <= 6:
            return day
        raise ValueError("day must be a weekday name or an integer from 0 to 6.")

    def assess(self, data: Mapping[str, Any]) -> Dict[str, Any]:
        """Return a risk band, confidence, and cautious financial prompt."""
        if not isinstance(data, Mapping):
            raise ValueError("Wellness check-in must be a mapping of named fields.")

        sleep_hours = self._number(data, "sleep_hours", 0.0, 24.0)
        energy = self._number(data, "energy", 0.0, 10.0)
        stress = self._number(data, "stress", 0.0, 10.0)
        hour_value = self._number(data, "hour", 0.0, 23.0)
        if not hour_value.is_integer():
            raise ValueError("hour must be a whole number from 0 to 23.")
        hour = int(hour_value)

        mood = str(data.get("mood", "")).strip().lower()
        if mood not in self.MOOD_SCORES:
            raise ValueError(
                f"mood must be one of: {', '.join(sorted(self.MOOD_SCORES))}."
            )
        day = self._day_number(data.get("day"))
        features = self._encode_features(
            sleep_hours,
            energy,
            stress,
            self.MOOD_SCORES[mood],
            hour,
            day,
        )
        prediction = str(self.model.predict([features])[0])
        probabilities = self.model.predict_proba([features])[0]
        classes = self.model.named_steps["kneighborsclassifier"].classes_
        probability_by_class = dict(zip(classes, probabilities))
        risk_score = float(
            probability_by_class.get("high", 0.0)
            + 0.5 * probability_by_class.get("moderate", 0.0)
        )

        return {
            "risk_level": prediction,
            "risk_score": round(risk_score, 3),
            "confidence": round(float(max(probabilities)), 3),
            "decision_tendency": self.DECISION_TENDENCIES[prediction],
            "recommendation": self.RECOMMENDATIONS[prediction],
        }
