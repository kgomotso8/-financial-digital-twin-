import numpy as np
import pandas as pd
from typing import Tuple, Dict, Any, Optional
from src.core.config import settings

class VolatilityEngine:
    """
    Structural Volatility Engine for Financial Inclusion.
    Calculates the RBLW (Survival Floor) and IVI (Income Volatility Index)
    to move the twin from 'Average Prediction' to 'Survival Modeling'.
    """

    @classmethod
    def calculate_rblw(cls, df_history: pd.DataFrame) -> float:
        """
        Calculates the Rolling Baseline Living Wage (RBLW).
        Defined as the 80th percentile of monthly 'NEED' spending over the last 90 days.
        """
        if df_history.empty:
            return float(settings.MINIMUM_LIQUID_BUFFER_ZAR)

        # Filter for 'NEED' classifications
        # Note: In a real system, we'd use a dedicated category mapping.
        # Here we assume the history contains a 'classification' column from OCR/Categorization.
        if "classification" in df_history.columns:
            needs_df = df_history[df_history["classification"] == "NEED"]
        else:
            # Fallback: use a subset of categories typically viewed as needs
            needs_cats = ["fuel", "groceries", "rent_vehicle"]
            needs_df = df_history[df_history["category"].isin(needs_cats)]

        if needs_df.empty:
            return float(settings.MINIMUM_LIQUID_BUFFER_ZAR)

        # Resample to monthly totals
        needs_df["timestamp"] = pd.to_datetime(needs_df["timestamp"])
        monthly_needs = needs_df.set_index("timestamp").resample("M")["amount_zar"].sum()

        if len(monthly_needs) == 0:
            return float(settings.MINIMUM_LIQUID_BUFFER_ZAR)

        # 80th Percentile for a conservative survival floor
        rblw = np.percentile(monthly_needs.values, 80)
        return float(rblw)

    @classmethod
    def calculate_ivi(cls, df_history: pd.DataFrame) -> float:
        """
        Calculates the Income Volatility Index (IVI).
        Based on the Coefficient of Variation (CV) of gig payouts.
        """
        if df_history.empty:
            return 0.0

        # Filter for payouts
        payouts = df_history[df_history["category"] == "gig_payout"]["amount_zar"]

        if len(payouts) < 2:
            return 0.0

        mean_inc = np.mean(payouts)
        std_inc = np.std(payouts)

        if mean_inc == 0:
            return 0.0

        # IVI = Coefficient of Variation
        ivi = std_inc / mean_inc
        return float(ivi)

    @classmethod
    def simulate_income_dip(cls, current_balance: float, rblw: float, predicted_monthly_inc: float, drop_pct: float) -> float:
        """
        Predicts survival runway (weeks) if income drops.
        """
        adjusted_income = predicted_monthly_inc * (1 - drop_pct)
        monthly_burn = rblw - adjusted_income

        if monthly_burn <= 0:
            return float('inf') # Survival is indefinite if adjusted income > survival floor

        # Weeks until zero
        survival_months = current_balance / monthly_burn
        return round(survival_months * 4.34, 2)

    @classmethod
    def simulate_loan_impact(cls, current_balance: float, rblw: float, monthly_inc: float, loan_amt: float, apr: float, term_months: int) -> float:
        """
        Models the impact of a micro-loan on survival runway.
        """
        # Simplified monthly repayment (Principal + Simple Interest)
        monthly_repayment = (loan_amt + (loan_amt * (apr / 100) * (term_months / 12))) / term_months

        new_monthly_burn = rblw + monthly_repayment - monthly_inc

        if new_monthly_burn <= 0:
            return float('inf')

        survival_months = (current_balance + loan_amt) / new_monthly_burn
        return round(survival_months * 4.34, 2)

    @classmethod
    def recommend_reserve_allocation(cls, surplus_amt: float, current_reserves: float, rblw: float, ivi: float) -> Dict[str, float]:
        """
        Recommends optimal split between liquid cash and reserves.
        """
        # Logic:
        # 1. If reserves < 3 months of RBLW, prioritize reserves heavily.
        # 2. If IVI is high (> 0.5), prioritize reserves.

        target_reserves = rblw * 3.0
        reserve_gap = max(0.0, target_reserves - current_reserves)

        if reserve_gap > 0:
            reserve_pct = 0.8 if ivi < 0.5 else 0.9
        else:
            reserve_pct = 0.4 if ivi < 0.5 else 0.6

        return {
            "to_reserves_zar": round(surplus_amt * reserve_pct, 2),
            "to_liquid_zar": round(surplus_amt * (1 - reserve_pct), 2),
            "reason": "High volatility" if ivi > 0.5 else "Standard allocation"
        }
