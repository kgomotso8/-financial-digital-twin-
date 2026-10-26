import math
from typing import Dict, Any, Tuple
import numpy as np

class FinancialDigitalTwinRLEnv:
    """
    Constrained Reinforcement Learning Environment for Financial Digital Twin.
    Simulates daily cash-flow dynamics with stochastic shocks.
    """
    def __init__(
        self,
        initial_balance: float = 1200.0,
        min_buffer_zar: float = 250.0,
        w1: float = 1.0,
        w2: float = 1.5,
        w3: float = 25.0,
        w4: float = 50.0
    ):
        self.balance = initial_balance
        self.emergency_savings = 0.0
        self.min_buffer = min_buffer_zar
        self.w1 = w1  # Savings reward weight
        self.w2 = w2  # Consumption smoothing weight
        self.w3 = w3  # Liquidity dip penalty weight
        self.w4 = w4  # Overdraft catastrophe penalty weight

    def step(
        self,
        action_sweep_frac: float,
        action_safe_spend_mult: float,
        daily_inflow: float,
        daily_expense_need: float,
        q10_downside: float
    ) -> Tuple[np.ndarray, float, bool, Dict[str, Any]]:
        """
        Executes a 1-day transition.
        action_sweep_frac: fraction in [0.0, 0.10]
        action_safe_spend_mult: fraction in [0.0, 1.0] of safe-to-spend
        """
        # Clamp inputs
        action_sweep_frac = float(np.clip(action_sweep_frac, 0.0, 0.10))
        action_safe_spend_mult = float(np.clip(action_safe_spend_mult, 0.0, 1.0))

        # 1. Micro-sweep calculation
        proposed_sweep = self.balance * action_sweep_frac
        # Pre-execution check
        actual_sweep = max(0.0, min(proposed_sweep, self.balance - self.min_buffer))
        self.balance -= actual_sweep
        self.emergency_savings += actual_sweep

        # 2. Dynamic safe-to-spend limit
        safe_to_spend_limit = max(0.0, (self.balance - self.min_buffer) * action_safe_spend_mult)

        # 3. Apply daily consumption and inflows
        actual_spend = min(self.balance, daily_expense_need)
        self.balance = self.balance - actual_spend + daily_inflow

        # 4. Reward computation
        # Term 1: Savings growth reward
        r_savings = self.w1 * math.log(1.0 + (actual_sweep / 100.0))

        # Term 2: Consumption smoothing reward
        denom = safe_to_spend_limit + 1e-4
        r_smooth = self.w2 * (1.0 - min(2.0, abs(actual_spend - safe_to_spend_limit) / denom))

        # Term 3: Liquidity dip penalty
        r_dip = 0.0
        if self.balance < self.min_buffer:
            dip_severity = (self.min_buffer - self.balance) / self.min_buffer
            r_dip = self.w3 * (dip_severity ** 2)

        # Term 4: Overdraft penalty
        r_overdraft = self.w4 if self.balance <= 0.0 else 0.0

        total_reward = r_savings + r_smooth - r_dip - r_overdraft

        info = {
            "balance_zar": round(self.balance, 2),
            "emergency_savings_zar": round(self.emergency_savings, 2),
            "actual_sweep_zar": round(actual_sweep, 2),
            "safe_to_spend_zar": round(safe_to_spend_limit, 2),
            "reward": round(total_reward, 4)
        }

        next_state = np.array([
            self.balance,
            q10_downside,
            self.emergency_savings,
            safe_to_spend_limit
        ], dtype=np.float32)

        done = self.balance <= 0.0
        return next_state, total_reward, done, info


class ConstrainedRLPolicyEngine:
    """
    Policy Evaluator for Real-Time Execution.
    Generates dynamic recommended actions balancing liquidity survival vs. micro-sweeps.
    """
    def __init__(self, min_buffer_zar: float = 250.0):
        self.min_buffer = min_buffer_zar

    def evaluate_policy(
        self,
        current_balance: float,
        q10_downside: float,
        days_to_dip: int,
        macro_shock_factor: float = 1.0
    ) -> Dict[str, float]:
        """
        Computes the optimal (a_sweep_frac, safe_to_spend_daily) action.
        Reduces sweep fraction aggressively if a cash dip is imminent.
        """
        # Margin above critical liquidity floor
        margin = max(0.0, current_balance - self.min_buffer)

        if margin <= 0.0 or days_to_dip <= 3 or q10_downside < self.min_buffer:
            # Imminent crunch or zero margin: zero micro-sweep, preserve cash
            sweep_fraction = 0.0
            safe_spend_daily = max(20.0, margin * 0.15)
        elif days_to_dip <= 7:
            # Moderate risk horizon
            sweep_fraction = 0.03 / max(1.0, macro_shock_factor)
            safe_spend_daily = margin * 0.30
        else:
            # Healthy liquidity zone
            # Sweep up to 8%-10% of surplus
            sweep_fraction = min(0.10, 0.06 + (margin / 15000.0))
            safe_spend_daily = margin * 0.50

        proposed_sweep_zar = round(margin * sweep_fraction, 2)
        safe_spend_daily_zar = round(safe_spend_daily, 2)

        return {
            "sweep_fraction": round(sweep_fraction, 4),
            "proposed_micro_sweep_zar": proposed_sweep_zar,
            "recommended_daily_safe_to_spend_zar": safe_spend_daily_zar
        }
