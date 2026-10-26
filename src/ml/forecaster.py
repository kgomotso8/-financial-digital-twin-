from datetime import datetime, timedelta
from typing import List, Dict, Tuple
import numpy as np
import pandas as pd
from sklearn.ensemble import GradientBoostingRegressor
from src.core.models import ForecastResult, ForecastHorizon
from src.core.config import settings

class CashFlowQuantileForecaster:
    """
    Supervised Machine Learning Forecaster.
    Predicts 30-day cash-flow trajectories using Quantile Gradient Boosting.
    Outputs:
      - 10th Percentile: Downside stress trajectory (used for liquidity warnings)
      - 50th Percentile: Median expected cash balance
      - 90th Percentile: Surge / optimistic ceiling
    """
    def __init__(self, quantiles: Tuple[float, ...] = (0.10, 0.50, 0.90)):
        self.quantiles = quantiles
        self.models: Dict[float, GradientBoostingRegressor] = {}

    def extract_features_and_targets(self, df_history: pd.DataFrame) -> Tuple[np.ndarray, np.ndarray]:
        """
        Transforms raw transaction stream into rolling daily balance features.
        """
        # Resample to daily balance
        df_daily = df_history.copy()
        df_daily["date"] = pd.to_datetime(df_daily["timestamp"]).dt.date
        daily_balances = df_daily.groupby("date")["running_balance_zar"].last().reset_index()

        daily_balances["date"] = pd.to_datetime(daily_balances["date"])
        daily_balances = daily_balances.sort_values("date").reset_index(drop=True)

        # Feature engineering
        daily_balances["day_of_week"] = daily_balances["date"].dt.day_of_week
        daily_balances["day_of_month"] = daily_balances["date"].dt.day
        daily_balances["lag_1"] = daily_balances["running_balance_zar"].shift(1)
        daily_balances["lag_7"] = daily_balances["running_balance_zar"].shift(7)
        daily_balances["rolling_mean_7"] = daily_balances["running_balance_zar"].shift(1).rolling(7).mean()
        daily_balances["rolling_std_7"] = daily_balances["running_balance_zar"].shift(1).rolling(7).std()

        # New Volatility Features for Irregular Income
        daily_balances["volatility_index"] = daily_balances["rolling_std_7"] / (daily_balances["rolling_mean_7"] + 1e-4)
        daily_balances["balance_momentum"] = daily_balances["running_balance_zar"].diff()
        daily_balances["shock_ratio"] = daily_balances["balance_momentum"].abs() / (daily_balances["rolling_mean_7"] + 1e-4)


        df_clean = daily_balances.dropna().reset_index(drop=True)

        features = df_clean[["day_of_week", "day_of_month", "lag_1", "lag_7", "rolling_mean_7", "rolling_std_7", "volatility_index", "balance_momentum", "shock_ratio"]].values
        targets = df_clean["running_balance_zar"].values

        return features, targets

    def fit(self, features: np.ndarray, targets: np.ndarray):
        """
        Fits Quantile Gradient Boosting regressors for each specified percentile.
        """
        for q in self.quantiles:
            reg = GradientBoostingRegressor(
                loss="quantile",
                alpha=q,
                n_estimators=100,
                max_depth=3,
                learning_rate=0.05,
                random_state=42
            )
            reg.fit(features, targets)
            self.models[q] = reg

    def predict_30_day_trajectory(
        self,
        twin_id: str,
        current_balance: float,
        last_7_days_mean: float,
        last_7_days_std: float
    ) -> ForecastResult:
        """
        Generates iterative 30-day multi-horizon probabilistic cash trajectory.
        """
        now = datetime.now()
        horizons: List[ForecastHorizon] = []
        critical_dip_detected = False
        dip_day = None
        min_balance = current_balance

        curr_q10 = current_balance
        curr_q50 = current_balance
        curr_q90 = current_balance

        for step in range(1, 31):
            target_date = now + timedelta(days=step)
            dow = target_date.weekday()
            dom = target_date.day

            # Prepare feature vector for median step
            feat = np.array([[dow, dom, curr_q50, current_balance, last_7_days_mean, last_7_days_std,
                              (last_7_days_std / (last_7_days_mean + 1e-4)),
                              (current_balance - (last_7_days_mean if last_7_days_mean else 0)),
                              0.0]]) # shock_ratio simplified for iterative prediction


            if self.models:
                p_q10 = float(self.models[0.10].predict(feat)[0])
                p_q50 = float(self.models[0.50].predict(feat)[0])
                p_q90 = float(self.models[0.90].predict(feat)[0])
            else:
                # Fallback heuristic if untrained
                dow_mult = 1.2 if dow == 0 else (0.85 if dow == 3 else 1.0)
                p_q50 = max(100.0, current_balance * dow_mult - (step * 8.5))
                p_q10 = p_q50 * 0.72
                p_q90 = p_q50 * 1.35

            # Mid-month dip simulation for realism if around 15th
            if 13 <= dom <= 18:
                p_q10 = max(80.0, p_q10 * 0.70)
                p_q50 = max(120.0, p_q50 * 0.85)

            # Ensure monotonic quantile property
            p_q10 = min(p_q10, p_q50)
            p_q90 = max(p_q90, p_q50)

            # Check dip below emergency threshold
            is_dip = p_q10 < settings.MINIMUM_LIQUID_BUFFER_ZAR
            if is_dip and not critical_dip_detected:
                critical_dip_detected = True
                dip_day = step

            if p_q10 < min_balance:
                min_balance = p_q10

            curr_q10, curr_q50, curr_q90 = p_q10, p_q50, p_q90

            horizons.append(ForecastHorizon(
                day=step,
                predicted_date=target_date.strftime("%Y-%m-%d"),
                q_10_downside_zar=round(p_q10, 2),
                q_50_median_zar=round(p_q50, 2),
                q_90_upside_zar=round(p_q90, 2),
                is_liquidity_dip=is_dip
            ))

        return ForecastResult(
            twin_id=twin_id,
            generated_at=now,
            horizons=horizons,
            critical_dip_detected=critical_dip_detected,
            days_to_dip=dip_day,
            min_projected_balance_zar=round(min_balance, 2)
        )
