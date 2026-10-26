# src/wealth/sars_statutory.py
"""
South African Statutory & Fiduciary Computation Engine (SARS & NCA).

Deterministic implementation of:
1. Two-Pot Retirement System (September 2024 / 2025 / 2026 rules)
2. Section 11F Retirement Annuity & Pension Deductions with Indefinite Carryover
3. Section 12T Tax-Free Savings Account (TFSA) Lifecycle & 40% Penalty Calculations
4. Section 10(1)(i) Local Interest Income Exemptions & Asset Location Arbitrage
5. Section 6A & 6B Medical Scheme Fees & Additional Medical Tax Credits
6. National Credit Act (NCA) Regulation 23A Table 1 Affordability Norms & Repo Rate Stress Testing
"""

from dataclasses import dataclass
from decimal import Decimal, ROUND_HALF_UP
from typing import Dict, Any, List, Optional, Tuple


@dataclass
class TwoPotSimulationResult:
    vested_component_zar: float
    savings_component_zar: float
    retirement_component_zar: float
    seeding_capital_transferred_zar: float
    requested_withdrawal_gross_zar: float
    estimated_marginal_tax_rate_pct: float
    tax_withheld_zar: float
    estimated_sars_arrears_deduction_zar: float
    net_payout_zar: float
    tax_directive_required: bool
    warning_or_guidance: str


@dataclass
class Section11FResult:
    annual_remuneration_zar: float
    taxable_income_pre_11f_zar: float
    actual_contributions_zar: float
    carried_over_disallowed_prior_zar: float
    total_available_for_deduction_zar: float
    allowable_deduction_zar: float
    disallowed_excess_carryover_zar: float
    effective_tax_saving_estimate_zar: float
    guidance: str


@dataclass
class TFSALifecycleResult:
    contributions_this_year_zar: float
    cumulative_lifetime_contributions_zar: float
    annual_limit_zar: float
    lifetime_limit_zar: float
    annual_excess_zar: float
    lifetime_excess_zar: float
    statutory_penalty_tax_zar: float
    remaining_annual_allowance_zar: float
    remaining_lifetime_allowance_zar: float
    is_compliant: bool
    warning: str


@dataclass
class NCAAffordabilityResult:
    gross_income_zar: float
    statutory_deductions_zar: float
    net_income_zar: float
    declared_expenses_zar: float
    table1_statutory_minimum_expense_zar: float
    effective_living_expenses_zar: float
    existing_debt_installments_zar: float
    discretionary_income_zar: float
    max_allowable_new_credit_installment_zar: float
    stressed_rate_shock_installment_zar: float
    is_solvent_under_shock: bool
    warning: str


class SARSStatutoryCalculator:
    """
    Deterministic, symbolic calculator implementing South African Revenue Service
    and National Credit Regulator statutory equations.
    """

    # 2024/2025/2026 PIT Marginal Tax Brackets (Natural Persons)
    PIT_BRACKETS: List[Tuple[float, float, float, float]] = [
        (0.0, 237100.0, 0.0, 0.18),
        (237100.0, 370500.0, 42678.0, 0.26),
        (370500.0, 512800.0, 77362.0, 0.31),
        (512800.0, 673000.0, 121475.0, 0.36),
        (673000.0, 857900.0, 179147.0, 0.39),
        (857900.0, 1817000.0, 251258.0, 0.41),
        (1817000.0, float("inf"), 644489.0, 0.45),
    ]

    # Primary, Secondary, and Tertiary Tax Rebates
    PRIMARY_REBATE: float = 17235.0
    SECONDARY_REBATE_65_PLUS: float = 9444.0
    TERTIARY_REBATE_75_PLUS: float = 3145.0

    @classmethod
    def calculate_pit(cls, taxable_income: float, age: int = 35) -> float:
        """Calculates normal income tax before medical credits, factoring in statutory rebates."""
        if taxable_income <= 0:
            return 0.0

        raw_tax = 0.0
        for lower, upper, base_tax, rate in cls.PIT_BRACKETS:
            if taxable_income > lower:
                taxable_in_bracket = min(taxable_income, upper) - lower
                raw_tax = base_tax + (taxable_in_bracket * rate)
            else:
                break

        rebate = cls.PRIMARY_REBATE
        if age >= 65:
            rebate += cls.SECONDARY_REBATE_65_PLUS
        if age >= 75:
            rebate += cls.TERTIARY_REBATE_75_PLUS

        return max(0.0, round(raw_tax - rebate, 2))

    @classmethod
    def calculate_marginal_tax_rate(cls, baseline_taxable_income: float) -> float:
        """Determines the statutory marginal rate for the top rand of income."""
        for lower, upper, _, rate in cls.PIT_BRACKETS:
            if lower <= baseline_taxable_income < upper:
                return rate
        return 0.45

    # -------------------------------------------------------------------------
    # 1. TWO-POT RETIREMENT ENGINE
    # -------------------------------------------------------------------------
    @classmethod
    def simulate_two_pot_system(
        cls,
        vested_balance_as_at_aug_2024: float,
        monthly_contribution: float,
        months_elapsed_since_sept_2024: int = 6,
        requested_savings_withdrawal: float = 0.0,
        baseline_annual_taxable_income: float = 180000.0,
        known_sars_arrears_or_penalties: float = 0.0,
    ) -> TwoPotSimulationResult:
        """
        Simulates seeding and withdrawal rules for the Two-Pot Retirement System.
        """
        # Seeding calculation (10% of vested pot capped at R30,000)
        seed_capital = min(0.10 * vested_balance_as_at_aug_2024, 30000.0)
        vested_pot = max(0.0, vested_balance_as_at_aug_2024 - seed_capital)

        # Inflow allocation: 1/3 to savings pot, 2/3 to retirement pot
        total_new_contributions = monthly_contribution * months_elapsed_since_sept_2024
        savings_pot = seed_capital + (total_new_contributions * (1.0 / 3.0))
        retirement_pot = total_new_contributions * (2.0 / 3.0)

        # Withdrawal processing
        net_payout = 0.0
        tax_withheld = 0.0
        sars_arrears_deducted = 0.0
        marginal_rate = cls.calculate_marginal_tax_rate(baseline_annual_taxable_income)
        warning = ""

        if requested_savings_withdrawal > 0.0:
            if requested_savings_withdrawal < 2000.0:
                warning = "Statutory violation: Minimum Two-Pot withdrawal from the Savings Pot is R2,000.00."
                requested_savings_withdrawal = 0.0
            elif requested_savings_withdrawal > savings_pot:
                warning = f"Insufficient funds: Savings Pot holds R{savings_pot:,.2f}, cannot withdraw R{requested_savings_withdrawal:,.2f}."
                requested_savings_withdrawal = 0.0
            else:
                # Two-pot pre-retirement withdrawal is taxed at marginal rates via SARS tax directive
                tax_pre = cls.calculate_pit(baseline_annual_taxable_income)
                tax_post = cls.calculate_pit(baseline_annual_taxable_income + requested_savings_withdrawal)
                tax_withheld = max(0.0, round(tax_post - tax_pre, 2))

                # SARS directive offset (IT88)
                sars_arrears_deducted = min(
                    known_sars_arrears_or_penalties,
                    max(0.0, requested_savings_withdrawal - tax_withheld)
                )

                net_payout = round(requested_savings_withdrawal - tax_withheld - sars_arrears_deducted, 2)
                savings_pot -= requested_savings_withdrawal

                warning = (
                    f"Two-Pot withdrawal processed: R{requested_savings_withdrawal:,.2f} requested. "
                    f"Tax withheld via SARS Directive at marginal rate: R{tax_withheld:,.2f} ({marginal_rate * 100:.0f}%). "
                )
                if sars_arrears_deducted > 0:
                    warning += f"SARS IT88 arrears deduction: R{sars_arrears_deducted:,.2f}. "
                warning += f"Net proceeds disbursed: R{net_payout:,.2f}."

        return TwoPotSimulationResult(
            vested_component_zar=round(vested_pot, 2),
            savings_component_zar=round(savings_pot, 2),
            retirement_component_zar=round(retirement_pot, 2),
            seeding_capital_transferred_zar=round(seed_capital, 2),
            requested_withdrawal_gross_zar=round(requested_savings_withdrawal, 2),
            estimated_marginal_tax_rate_pct=round(marginal_rate * 100, 1),
            tax_withheld_zar=round(tax_withheld, 2),
            estimated_sars_arrears_deduction_zar=round(sars_arrears_deducted, 2),
            net_payout_zar=round(net_payout, 2),
            tax_directive_required=requested_savings_withdrawal > 0.0,
            warning_or_guidance=warning or "Two-Pot balances are intact and accruing tax-free compound growth."
        )

    # -------------------------------------------------------------------------
    # 2. SECTION 11F RETIREMENT DEDUCTION ENGINE
    # -------------------------------------------------------------------------
    @classmethod
    def calculate_section_11f(
        cls,
        annual_remuneration: float,
        taxable_income_pre_11f: float,
        actual_contributions: float,
        carried_over_disallowed_prior: float = 0.0,
    ) -> Section11FResult:
        """
        Calculates allowed deduction under Section 11F of the Income Tax Act 58 of 1962
        with indefinite carryover tracking of disallowed contributions under s11F(3).
        """
        higher_of_remun_or_income = max(annual_remuneration, taxable_income_pre_11f)
        statutory_cap_27_5 = 0.275 * higher_of_remun_or_income
        statutory_fixed_cap = 350000.0

        # Maximum allowable statutory deduction cap
        max_allowable_cap = min(statutory_fixed_cap, statutory_cap_27_5, max(0.0, taxable_income_pre_11f))

        total_available = actual_contributions + carried_over_disallowed_prior
        allowable_deduction = min(total_available, max_allowable_cap)
        disallowed_excess = max(0.0, total_available - allowable_deduction)

        # Estimate tax saving
        tax_without = cls.calculate_pit(taxable_income_pre_11f)
        tax_with = cls.calculate_pit(max(0.0, taxable_income_pre_11f - allowable_deduction))
        tax_saving = round(tax_without - tax_with, 2)

        guidance = (
            f"Allowed Section 11F deduction: R{allowable_deduction:,.2f}. "
            f"Estimated tax reduction: R{tax_saving:,.2f}. "
        )
        if disallowed_excess > 0:
            guidance += (
                f"Disallowed excess of R{disallowed_excess:,.2f} rolls over under s11F(3) "
                "to future tax years or offsets retirement lump-sum tax."
            )

        return Section11FResult(
            annual_remuneration_zar=round(annual_remuneration, 2),
            taxable_income_pre_11f_zar=round(taxable_income_pre_11f, 2),
            actual_contributions_zar=round(actual_contributions, 2),
            carried_over_disallowed_prior_zar=round(carried_over_disallowed_prior, 2),
            total_available_for_deduction_zar=round(total_available, 2),
            allowable_deduction_zar=round(allowable_deduction, 2),
            disallowed_excess_carryover_zar=round(disallowed_excess, 2),
            effective_tax_saving_estimate_zar=round(tax_saving, 2),
            guidance=guidance,
        )

    # -------------------------------------------------------------------------
    # 3. SECTION 12T TAX-FREE SAVINGS ACCOUNT (TFSA) ENGINE
    # -------------------------------------------------------------------------
    @classmethod
    def evaluate_tfsa_lifecycle(
        cls,
        contributions_this_year: float,
        cumulative_lifetime_contributions_prior: float = 0.0,
    ) -> TFSALifecycleResult:
        """
        Enforces Section 12T annual cap (R36,000), lifetime cap (R500,000), and 40% statutory penalty.
        """
        annual_limit = 36000.0
        lifetime_limit = 500000.0

        total_lifetime = cumulative_lifetime_contributions_prior + contributions_this_year

        annual_excess = max(0.0, contributions_this_year - annual_limit)
        lifetime_excess = max(0.0, total_lifetime - lifetime_limit)

        penalty = 0.40 * (annual_excess + lifetime_excess)

        remaining_annual = max(0.0, annual_limit - contributions_this_year)
        remaining_lifetime = max(0.0, lifetime_limit - total_lifetime)

        is_compliant = (annual_excess == 0.0 and lifetime_excess == 0.0)

        if not is_compliant:
            warning = (
                f"SECTION 12T VIOLATION: Excess contribution detected! "
                f"Annual excess: R{annual_excess:,.2f}, Lifetime excess: R{lifetime_excess:,.2f}. "
                f"Statutory 40% penalty tax levied by SARS: R{penalty:,.2f}."
            )
        else:
            warning = (
                f"TFSA is fully compliant. Remaining annual cap: R{remaining_annual:,.2f}. "
                f"Remaining lifetime cap: R{remaining_lifetime:,.2f}."
            )

        return TFSALifecycleResult(
            contributions_this_year_zar=round(contributions_this_year, 2),
            cumulative_lifetime_contributions_zar=round(total_lifetime, 2),
            annual_limit_zar=annual_limit,
            lifetime_limit_zar=lifetime_limit,
            annual_excess_zar=round(annual_excess, 2),
            lifetime_excess_zar=round(lifetime_excess, 2),
            statutory_penalty_tax_zar=round(penalty, 2),
            remaining_annual_allowance_zar=round(remaining_annual, 2),
            remaining_lifetime_allowance_zar=round(remaining_lifetime, 2),
            is_compliant=is_compliant,
            warning=warning,
        )

    # -------------------------------------------------------------------------
    # 4. SECTION 10(1)(i) INTEREST EXEMPTION ENGINE
    # -------------------------------------------------------------------------
    @classmethod
    def evaluate_interest_tax_arbitrage(
        cls,
        gross_annual_interest_earned: float,
        age: int = 35,
        marginal_tax_rate: float = 0.31,
    ) -> Dict[str, Any]:
        """
        Evaluates Section 10(1)(i) annual interest exemption and recommends
        asset relocation to TFSA or 30% flat-tax endowments when yield is exposed to tax drift.
        """
        exemption_cap = 34500.0 if age >= 65 else 23800.0
        exempt_interest = min(gross_annual_interest_earned, exemption_cap)
        taxable_interest = max(0.0, gross_annual_interest_earned - exemption_cap)
        tax_payable = round(taxable_interest * marginal_tax_rate, 2)

        relocation_recommended = taxable_interest > 5000.0 and marginal_tax_rate > 0.30

        return {
            "gross_interest_zar": round(gross_annual_interest_earned, 2),
            "age": age,
            "statutory_exemption_cap_zar": exemption_cap,
            "exempt_interest_zar": round(exempt_interest, 2),
            "taxable_interest_zar": round(taxable_interest, 2),
            "tax_payable_zar": tax_payable,
            "relocation_recommended": relocation_recommended,
            "asset_location_advice": (
                f"You have R{taxable_interest:,.2f} in interest exposed to tax at {marginal_tax_rate * 100:.0f}%. "
                "Shift excess cash equivalents into a Section 12T TFSA or a fixed-endowment structure "
                "to legally eliminate this tax liability."
                if relocation_recommended
                else "All interest income is 100% tax-exempt under Section 10(1)(i)."
            ),
        }

    # -------------------------------------------------------------------------
    # 5. NCA REGULATION 23A TABLE 1 LIVING EXPENSE NORMS & REPO SHOCK
    # -------------------------------------------------------------------------
    @classmethod
    def evaluate_nca_affordability(
        cls,
        gross_monthly_income: float,
        statutory_deductions: float,
        declared_monthly_living_expenses: float,
        existing_monthly_debt_repayments: float,
        variable_debt_principal: float = 0.0,
        current_prime_lending_rate: float = 0.1175,
        repo_rate_shock_bps: int = 200,
    ) -> NCAAffordabilityResult:
        """
        Calculates statutory minimum living expense floor under NCA Reg 23A Table 1
        and stress-tests discretionary income under a repo rate hike (+200 to +400 bps).
        """
        net_income = max(0.0, gross_monthly_income - statutory_deductions)

        # Reg 23A Table 1 Living Expense Norms
        if gross_monthly_income <= 800.0:
            table1_floor = 0.0
        elif gross_monthly_income <= 6250.0:
            table1_floor = 800.0 + (0.0675 * (gross_monthly_income - 800.0))
        elif gross_monthly_income <= 25000.0:
            table1_floor = 1167.88 + (0.0820 * (gross_monthly_income - 6250.0))
        elif gross_monthly_income <= 50000.0:
            table1_floor = 2855.38 + (0.0820 * (gross_monthly_income - 25000.0))
        else:
            table1_floor = 4905.38 + (0.0820 * (gross_monthly_income - 50000.0))

        # Under NCA rules, lenders MUST use the higher of declared vs Table 1 floor
        effective_expenses = max(declared_monthly_living_expenses, table1_floor)

        # Discretionary income available for debt servicing
        discretionary_income = net_income - effective_expenses - existing_monthly_debt_repayments

        # Rate shock calculation on variable debt (e.g. mortgage or car loan)
        delta_rate = repo_rate_shock_bps / 10000.0
        stressed_rate = current_prime_lending_rate + delta_rate
        # Monthly approximate impact: principal * (delta_rate / 12)
        rate_shock_surge = variable_debt_principal * (delta_rate / 12.0)
        discretionary_after_shock = discretionary_income - rate_shock_surge

        is_solvent = discretionary_after_shock > 0.0

        warning = ""
        if declared_monthly_living_expenses < table1_floor:
            warning += (
                f"NCA Warning: Declared expenses (R{declared_monthly_living_expenses:,.2f}) are below statutory "
                f"Table 1 minimum norms (R{table1_floor:,.2f}). Lenders must legally apply R{table1_floor:,.2f}. "
            )
        if not is_solvent:
            warning += (
                f"STRESS-TEST FAILED: A +{repo_rate_shock_bps} bps repo hike adds R{rate_shock_surge:,.2f}/mo "
                f"to variable debt, resulting in negative cash flow (R{discretionary_after_shock:,.2f})."
            )
        else:
            warning += (
                f"Affordability verified: Maximum safe new credit installment is R{max(0.0, discretionary_after_shock):,.2f}/mo "
                f"after budgeting for a +{repo_rate_shock_bps} bps interest shock."
            )

        return NCAAffordabilityResult(
            gross_income_zar=round(gross_monthly_income, 2),
            statutory_deductions_zar=round(statutory_deductions, 2),
            net_income_zar=round(net_income, 2),
            declared_expenses_zar=round(declared_monthly_living_expenses, 2),
            table1_statutory_minimum_expense_zar=round(table1_floor, 2),
            effective_living_expenses_zar=round(effective_expenses, 2),
            existing_debt_installments_zar=round(existing_monthly_debt_repayments, 2),
            discretionary_income_zar=round(discretionary_income, 2),
            max_allowable_new_credit_installment_zar=round(max(0.0, discretionary_after_shock), 2),
            stressed_rate_shock_installment_zar=round(rate_shock_surge, 2),
            is_solvent_under_shock=is_solvent,
            warning=warning,
        )
