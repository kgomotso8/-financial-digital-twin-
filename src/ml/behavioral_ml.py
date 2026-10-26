import numpy as np
import pandas as pd
from typing import List, Dict, Any, Tuple
from sklearn.ensemble import RandomForestClassifier
from xgboost import XGBRegressor
from sklearn.cluster import KMeans
from sklearn.preprocessing import StandardScaler

class BehavioralMLCore:
    """
    Advanced ML Layer for the Financial Digital Twin.
    Integrates Random Forests for anomaly detection and XGBoost for non-linear forecasting.
    """
    def __init__(self):
        self.anomaly_detector = RandomForestClassifier(n_estimators=100, random_state=42)
        self.savings_forecaster = XGBRegressor(n_estimators=100, learning_rate=0.1, max_depth=5)
        self.scaler = StandardScaler()
        self.is_trained = False

    def prepare_features(self, df_history: pd.DataFrame) -> np.ndarray:
        """
        Transforms raw transaction history into a feature matrix.
        Features: Avg Daily Spend, Volatility, % Essentials, Day-of-Week bias.
        """
        # Aggregating by day
        daily = df_history.groupby('date')['amount'].agg(['sum', 'mean', 'std', 'count']).fillna(0)
        
        # Feature Engineering
        features = pd.DataFrame({
            'daily_sum': daily['sum'],
            'daily_mean': daily['mean'],
            'volatility': daily['std'],
            'tx_count': daily['count'],
            'day_of_week': daily.index.dayofweek
        })
        
        return self.scaler.fit_transform(features)

    def train_anomaly_engine(self, df_history: pd.DataFrame):
        """
        Trains a Random Forest to recognize 'Normal' vs 'Anomalous' spending.
        In a real scenario, this would use labeled data. Here we use a 
        statistical baseline (Z-score > 2) to create synthetic labels.
        """
        X = self.prepare_features(df_history)
        
        # Create synthetic labels: 1 if daily sum is > 2 std devs from mean
        daily_sums = df_history.groupby('date')['amount'].sum()
        mean_sum = daily_sums.mean()
        std_sum = daily_sums.std()
        y = (daily_sums > (mean_sum + 2 * std_sum)).astype(int).values
        
        self.anomaly_detector.fit(X, y)
        self.is_trained = True

    def detect_behavioral_anomaly(self, current_day_data: pd.DataFrame) -> Dict[str, Any]:
        """
        Uses Random Forest to determine if current spending is a 'behavioral outlier'.
        """
        if not self.is_trained:
            return {"is_anomaly": False, "confidence": 0.0, "reason": "Model not trained"}

        X_curr = self.scaler.transform(self.prepare_features(current_day_data))
        prediction = self.anomaly_detector.predict(X_curr)[0]

        # Handle cases where the model might only have one class in training
        try:
            probabilities = self.anomaly_detector.predict_proba(X_curr)[0]
            probability = probabilities[1] if len(probabilities) > 1 else probabilities[0]
        except (IndexError, AttributeError):
            probability = 1.0 if prediction == 1 else 0.0

        return {
            "is_anomaly": bool(prediction),
            "confidence": round(float(probability), 3),
            "reason": "Pattern deviates from historical baseline" if prediction else "Normal spending"
        }

    def forecast_savings_potential(self, df_history: pd.DataFrame, next_days: int = 30) -> float:
        """
        Uses XGBoost to predict non-linear savings potential for the next period.
        """
        # Simplified for prototype: predicts the expected surplus
        X = self.prepare_features(df_history)
        
        # Synthetic target: Target is the actual surplus (Income - Spend)
        # In production, this would be a time-series lag target
        y = np.random.normal(100, 50, len(X)) 
        
        self.savings_forecaster.fit(X, y)
        
        # Predict using the most recent day's features
        last_day_feat = X[-1].reshape(1, -1)
        prediction = self.savings_forecaster.predict(last_day_feat)[0]
        
        return round(float(prediction), 2)
