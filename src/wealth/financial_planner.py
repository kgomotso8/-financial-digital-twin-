from datetime import datetime
from typing import Dict, Any, List, Optional
from src.core.models import (
    ComprehensiveFinancialPlan,
    DebtPayoffStrategy,
    CreditFacility
)
from src.wealth.debt_manager import SouthAfricanDebtManager
from src.wealth.macro_indicators import MacroeconomicIndicatorEngine

class HolisticFinancialAndEstatePlanner:
    """
    Holistic Wealth Advisory Engine for South African Digital Twins:
    - Synthesizes user behavioral spending habits and cash-flow trajectories.
    - Structures debt elimination via Debt Avalanche.
    - Designs tax-efficient investment portfolios (TFSA, RSA Retail Bonds, Stokvels).
    - Advises on SARS Turnover Tax for informal/gig businesses.
    - Delivers Estate & Legacy Planning (Wills, beneficiary designations, estate duty).
    """

    @classmethod
    def generate_comprehensive_plan(
        cls,
        twin_id: str,
        liquid_balance: float,
        monthly_inflow_estimate: float = 8500.0,
        monthly_needs_estimate: float = 4200.0,
        behavioral_archetype: str = "The High-Stamina Night Hawk",
        facilities: Optional[List[CreditFacility]] = None,
        language: str = "isiZulu"
    ) -> ComprehensiveFinancialPlan:
        if facilities is None:
            facilities = SouthAfricanDebtManager.get_sample_driver_credit_portfolio()

        macro = MacroeconomicIndicatorEngine.get_live_metrics()

        # 1. Emergency Buffer Target (3 months of essential needs)
        emergency_target = round(monthly_needs_estimate * 3.0, 2)

        # 2. Debt Avalanche Strategy
        debt_strategy = SouthAfricanDebtManager.calculate_debt_avalanche_strategy(
            facilities=facilities,
            extra_monthly_repayment_zar=350.00
        )

        # 3. Electricity & Utility Optimization
        electricity_analysis = MacroeconomicIndicatorEngine.evaluate_electricity_incline_block_tariff(monthly_kwh=480.0)
        utility_savings = electricity_analysis["block_2_tariff_penalty_zar"]

        # 4. Investment Recommendations
        investment_roadmap = {
            "tier_1_emergency_pocket": {
                "name": "High-Yield Liquid Pocket (PayShap Linked)",
                "target_zar": emergency_target,
                "current_progress_pct": min(100.0, round((liquid_balance / emergency_target) * 100, 1)),
                "interest_rate_target": "7.5% - 8.25% Call Rate",
                "purpose": "Protects against mid-month cash cliffs and vehicle breakdown without loan sharks."
            },
            "tier_2_tax_free_savings": {
                "name": "SARS Section 12T Tax-Free Savings Account (TFSA)",
                "annual_limit_zar": macro.tfsa_annual_limit_zar,
                "monthly_contribution_target_zar": 500.00,
                "recommended_asset": "Satrix Top 40 / Satrix MSCI World ETF (Total Expense Ratio 0.25%)",
                "tax_benefit": "100% Tax-Free on dividends, capital gains, and interest for life."
            },
            "tier_3_guaranteed_income": {
                "name": "RSA Retail Savings Bonds (National Treasury)",
                "minimum_deposit_zar": 250.00,
                "current_rate_range": "8.75% (2-Year Fixed) to 10.25% (5-Year Fixed)",
                "guarantee": "Backed 100% by the South African Government."
            },
            "tier_4_community_wealth": {
                "name": "Digitized Rotational Stokvel Pocket",
                "monthly_allocation_zar": 300.00,
                "purpose": "Collective township grocery wholesale and vehicle fleet maintenance pooling."
            }
        }

        # 5. SARS Tax Strategy (Informal & Gig Workers)
        tax_strategy = {
            "sars_turnover_tax_for_micro_business": {
                "eligible": monthly_inflow_estimate * 12 <= macro.sars_turnover_tax_threshold_zar,
                "tax_rate": "0% tax on annual turnover up to R335,000!",
                "standard_income_tax_comparison": (
                    f"At annual turnover of R{monthly_inflow_estimate * 12:,.2f}, standard PIT would tax up to 18%-26%. "
                    "Registering for Turnover Tax with SARS reduces tax liability to near zero."
                )
            },
            "fuel_and_vehicle_deductions": {
                "advice": "Maintain the Digital Twin's automated electronic logbook to claim fuel and lease depreciation."
            }
        }

        # 6. Estate & Legacy Planning Strategy
        estate_roadmap = {
            "valid_will_and_testament": {
                "status": "URGENT_RECOMMENDATION",
                "guidance": (
                    "Draft a basic legally compliant Last Will and Testament. Under South African Intestate Succession Act, "
                    "dying without a will freezes your bank account and delays funds to your family for 12-24 months."
                ),
                "free_service": "Available free of charge during National Wills Week through Law Society of South Africa."
            },
            "beneficiary_nomination_audit": {
                "funeral_policies": "Verify direct beneficiary nomination to allow claims to pay out within 24-48 hours.",
                "estate_duty_threshold": "Under Section 4A of the Estate Duty Act, first R3,500,000 of estate is 100% tax-free."
            }
        }

        # 7. Action Milestones
        milestones = [
            f"Phase 1: Build R{emergency_target:,.2f} liquid buffer in High-Yield Pocket.",
            f"Phase 2: Eliminate 29.25% Truworths/TFG store debt using Debt Avalanche (Saves R{debt_strategy.interest_saved_via_avalanche_zar:.2f}).",
            "Phase 3: Audit credit life insurance and split municipal electricity tokens to stay in Block 1 tariff.",
            "Phase 4: Open Section 12T TFSA investing R250 - R500/month into low-cost index ETFs.",
            "Phase 5: Execute free Last Will and Testament with designated beneficiaries."
        ]

        # Vernacular localized summary
        if language == "isiZulu":
            vernacular = (
                f"Icebo lakho lezezimali lihleliwe: Okokuqala, bopha imali esikhwameni sezimo eziphuthumayo ifinyelele ku-R{emergency_target:,.2f}. "
                f"Sula izikweletu zezingubo ezibiza u-29.25% wenzalo ngokushesha. Qala i-TFSA yokonga engatheliswa ntela kwa-SARS!"
            )
        elif language == "Sesotho":
            vernacular = (
                f"Leano la hao la ditjhelete le lokile: Qala ka ho boloka R{emergency_target:,.2f} bakeng sa maemo a tšohanyetso. "
                "Hlakola dikoloto tsa diaparo tse nang le tswala e hodimo (29.25%). Sebedisa polokelo e sa lefisweng lekgetho ke SARS (TFSA)."
            )
        elif language == "Afrikaans":
            vernacular = (
                f"Jou omvattende finansiële plan: Bou eers jou noodgevalle-buffer tot R{emergency_target:,.2f}. "
                "Delg jou hoë-rente klerewinkelskuld (29.25%) af met die Skuld-Lawine-metode, en begin met 'n belastingvrye spaarrekening (TFSA)."
            )
        else:
            vernacular = (
                f"Your holistic wealth plan: Prioritize reaching your R{emergency_target:,.2f} emergency buffer. "
                "Extinguish 29.25% store card interest bleed with the Debt Avalanche, optimize electricity block tariffs, and open a Section 12T TFSA."
            )

        return ComprehensiveFinancialPlan(
            twin_id=twin_id,
            generated_at=datetime.utcnow(),
            behavioral_spending_archetype=behavioral_archetype,
            emergency_buffer_target_zar=emergency_target,
            debt_strategy=debt_strategy,
            utilities_savings_identified_zar=round(utility_savings, 2),
            investment_recommendations=investment_roadmap,
            tax_optimization_strategy=tax_strategy,
            estate_planning_roadmap=estate_roadmap,
            priority_milestones=milestones,
            vernacular_summary=vernacular
        )
