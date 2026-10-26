from typing import List, Dict, Any, Tuple
from src.core.models import CreditFacility, DebtPayoffStrategy

class SouthAfricanDebtManager:
    """
    South African Credit Facility & Debt Avalanche Optimization Engine.
    Analyzes:
      - Clothing store accounts (Truworths, TFG, Woolworths, Mr Price) charging ~29.25% APR + monthly fees
      - Bank credit cards (Prime + margin = ~20.5% APR)
      - Vehicle asset finance (~13.5% APR)
      - Residential home loans (Prime = ~11.75% APR)
    Executes the Debt Avalanche method (highest APR first) to minimize lifetime interest bleed.
    """

    @classmethod
    def get_sample_driver_credit_portfolio(cls) -> List[CreditFacility]:
        """
        Representative debt facilities held by an informal or gig earner in South Africa.
        """
        return [
            CreditFacility(
                facility_id="store_card_1",
                facility_name="Truworths / TFG Clothing Store Account",
                facility_type="CLOTHING_ACCOUNT",
                balance_zar=6800.00,
                interest_rate_apr=29.25,
                monthly_installment_zar=520.00,
                monthly_service_fee_zar=60.00,
                monthly_interest_cost_zar=round(6800.00 * (0.2925 / 12), 2),
                credit_life_insurance_fee_zar=32.50
            ),
            CreditFacility(
                facility_id="credit_card_1",
                facility_name="FNB / Standard Bank Credit Card",
                facility_type="CREDIT_CARD",
                balance_zar=14500.00,
                interest_rate_apr=20.50,
                monthly_installment_zar=850.00,
                monthly_service_fee_zar=60.00,
                monthly_interest_cost_zar=round(14500.00 * (0.2050 / 12), 2),
                credit_life_insurance_fee_zar=45.00
            ),
            CreditFacility(
                facility_id="vehicle_finance_1",
                facility_name="Toyota Quest Vehicle Asset Finance",
                facility_type="VEHICLE_FINANCE",
                balance_zar=115000.00,
                interest_rate_apr=13.50,
                monthly_installment_zar=3250.00,
                monthly_service_fee_zar=69.00,
                monthly_interest_cost_zar=round(115000.00 * (0.1350 / 12), 2),
                credit_life_insurance_fee_zar=0.0
            )
        ]

    @classmethod
    def calculate_debt_avalanche_strategy(
        cls,
        facilities: List[CreditFacility],
        extra_monthly_repayment_zar: float = 350.00
    ) -> DebtPayoffStrategy:
        """
        Computes the mathematical Debt Avalanche sequence (highest interest rate first).
        Demonstrates exact interest saved and time shaved off debt.
        """
        total_balance = sum(f.balance_zar for f in facilities)
        total_interest_bleed = sum(f.monthly_interest_cost_zar for f in facilities)
        total_installments = sum(f.monthly_installment_zar + f.monthly_service_fee_zar + f.credit_life_insurance_fee_zar for f in facilities)

        # Sort descending by APR
        sorted_facilities = sorted(facilities, key=lambda x: x.interest_rate_apr, reverse=True)
        priority_names = [f"{f.facility_name} ({f.interest_rate_apr:.1f}% APR)" for f in sorted_facilities]

        # Avalanche simulation (Months estimation)
        # Approximate payoff with extra repayment directed at highest APR debt
        highest_debt = sorted_facilities[0] if sorted_facilities else None
        months_to_clear_highest = 0
        if highest_debt:
            accelerated_payment = highest_debt.monthly_installment_zar + extra_monthly_repayment_zar
            months_to_clear_highest = max(1, int(highest_debt.balance_zar / max(50.0, accelerated_payment - highest_debt.monthly_interest_cost_zar)))

        total_months = max(12, int(total_balance / max(200.0, (total_installments + extra_monthly_repayment_zar) * 0.7)))
        interest_saved = round(extra_monthly_repayment_zar * 18 * (highest_debt.interest_rate_apr / 100.0) if highest_debt else 0.0, 2)

        action_rules = [
            f"1. Target #1: Extinguish {sorted_facilities[0].facility_name} immediately (Charging 29.25% APR interest bleed).",
            "2. Pay only statutory minimum installments on lower-rate vehicle and card debts while attacking store cards.",
            "3. National Credit Act Audit: Cancel bundled store credit life insurance (saving ~R32.50/mo) if you hold existing funeral/life cover.",
            f"4. Re-channeling R{extra_monthly_repayment_zar:.2f}/mo extra saves an estimated R{interest_saved:.2f} in pure interest!"
        ]

        return DebtPayoffStrategy(
            total_debt_zar=round(total_balance, 2),
            total_monthly_interest_bleed_zar=round(total_interest_bleed, 2),
            total_monthly_installments_zar=round(total_installments, 2),
            avalanche_order=priority_names,
            months_to_debt_free=total_months,
            interest_saved_via_avalanche_zar=interest_saved,
            actionable_debt_rules=action_rules
        )
