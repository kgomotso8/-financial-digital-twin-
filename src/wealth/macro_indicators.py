from typing import Dict, Any, List
from src.core.models import MacroeconomicMetrics

class MacroeconomicIndicatorEngine:
    """
    South African Macroeconomic, Monetary Policy & Fiscal Monitor.
    Tracks:
      - South African Reserve Bank (SARB) Repo Rate & Prime Lending Rate
      - Headline Consumer Price Index (Stats SA CPI) & Food/Transport Inflation
      - 15% Value Added Tax (VAT) and VAT-exempt zero-rated baskets
      - NERSA approved Eskom & Municipal electricity block tariffs
      - SARS Tax-Free Savings Account (TFSA) & Turnover Tax thresholds
    """
    CURRENT_METRICS = MacroeconomicMetrics(
        sarb_repo_rate_pct=8.25,
        prime_lending_rate_pct=11.75,
        headline_cpi_pct=5.30,
        food_inflation_pct=4.80,
        vat_rate_pct=15.00,
        eskom_nersa_hike_pct=12.72,
        tfsa_annual_limit_zar=36000.00,
        sars_turnover_tax_threshold_zar=1000000.00
    )

    @classmethod
    def get_live_metrics(cls) -> MacroeconomicMetrics:
        return cls.CURRENT_METRICS

    @classmethod
    def calculate_interest_rate_sensitivity(
        cls,
        home_loan_balance_zar: float = 750000.0,
        vehicle_finance_balance_zar: float = 160000.0,
        rate_change_basis_points: int = 50  # e.g. +50 bps = +0.50%
    ) -> Dict[str, Any]:
        """
        Calculates exact monthly debt servicing impact of a SARB interest rate hike or cut.
        """
        current_prime = cls.CURRENT_METRICS.prime_lending_rate_pct
        delta_rate = rate_change_basis_points / 100.0
        new_prime = current_prime + delta_rate

        # Monthly payment estimation for 20-year bond (240 months)
        r_curr = (current_prime / 100.0) / 12.0
        r_new = (new_prime / 100.0) / 12.0
        n_bond = 240

        bond_curr_pmt = home_loan_balance_zar * (r_curr * (1 + r_curr)**n_bond) / ((1 + r_curr)**n_bond - 1)
        bond_new_pmt = home_loan_balance_zar * (r_new * (1 + r_new)**n_bond) / ((1 + r_new)**n_bond - 1)
        bond_delta = round(bond_new_pmt - bond_curr_pmt, 2)

        # Monthly payment estimation for 5-year vehicle finance (60 months)
        n_car = 60
        r_car_curr = ((current_prime + 1.5) / 100.0) / 12.0
        r_car_new = ((new_prime + 1.5) / 100.0) / 12.0

        car_curr_pmt = vehicle_finance_balance_zar * (r_car_curr * (1 + r_car_curr)**n_car) / ((1 + r_car_curr)**n_car - 1)
        car_new_pmt = vehicle_finance_balance_zar * (r_car_new * (1 + r_car_new)**n_car) / ((1 + r_car_new)**n_car - 1)
        car_delta = round(car_new_pmt - car_curr_pmt, 2)

        total_monthly_delta = round(bond_delta + car_delta, 2)

        direction = "increase" if rate_change_basis_points > 0 else "saving"
        advice = (
            f"A {abs(rate_change_basis_points)} bps rate shift changes your monthly fixed debt by R{abs(total_monthly_delta):.2f}. "
            f"Home loan monthly adjustment: R{abs(bond_delta):.2f}; Vehicle loan adjustment: R{abs(car_delta):.2f}."
        )

        return {
            "rate_change_basis_points": rate_change_basis_points,
            "current_prime_pct": current_prime,
            "projected_prime_pct": new_prime,
            "bond_monthly_delta_zar": bond_delta,
            "vehicle_monthly_delta_zar": car_delta,
            "total_monthly_debt_impact_zar": total_monthly_delta,
            "direction": direction,
            "advisory_summary": advice
        }

    @classmethod
    def evaluate_electricity_incline_block_tariff(cls, monthly_kwh: float = 480.0) -> Dict[str, Any]:
        """
        Calculates municipal electricity cost across Incline Block Tariffs (IBT).
        Block 1: 0 - 350 kWh (Subsidized: ~R2.25 / kWh)
        Block 2: > 350 kWh (Punitive: ~R3.45 / kWh)
        """
        block_1_limit = 350.0
        b1_rate = 2.25
        b2_rate = 3.45

        if monthly_kwh <= block_1_limit:
            cost = monthly_kwh * b1_rate
            b2_usage = 0.0
            excess_penalty = 0.0
        else:
            b1_cost = block_1_limit * b1_rate
            b2_usage = monthly_kwh - block_1_limit
            b2_cost = b2_usage * b2_rate
            cost = b1_cost + b2_cost
            excess_penalty = b2_usage * (b2_rate - b1_rate)

        annual_nersa_impact = round(cost * (cls.CURRENT_METRICS.eskom_nersa_hike_pct / 100.0), 2)

        return {
            "total_kwh_consumed": monthly_kwh,
            "block_1_subsidized_kwh": min(monthly_kwh, block_1_limit),
            "block_2_punitive_kwh": max(0.0, monthly_kwh - block_1_limit),
            "total_monthly_electricity_cost_zar": round(cost, 2),
            "block_2_tariff_penalty_zar": round(excess_penalty, 2),
            "annual_nersa_hike_increase_zar": annual_nersa_impact,
            "optimization_tip": (
                f"You consumed {b2_usage:.1f} kWh in punitive Block 2, costing an extra R{excess_penalty:.2f}. "
                "Splitting token purchases across calendar month boundaries keeps consumption inside Block 1!"
            )
        }
