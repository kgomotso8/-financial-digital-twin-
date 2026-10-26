import pytest
from src.wealth.sars_statutory import SARSStatutoryCalculator
from src.wealth.matrimonial_engine import SouthAfricanMatrimonialEngine

def test_sars_pit_calculation():
    # Below rebate threshold
    tax_zero = SARSStatutoryCalculator.calculate_pit(50000.0, age=30)
    assert tax_zero == 0.0

    # Higher bracket
    tax_standard = SARSStatutoryCalculator.calculate_pit(300000.0, age=30)
    assert tax_standard > 0.0

def test_two_pot_simulation():
    res = SARSStatutoryCalculator.simulate_two_pot_system(
        vested_balance_as_at_aug_2024=100000.0,
        monthly_contribution=3000.0,
        months_elapsed_since_sept_2024=6,
        requested_savings_withdrawal=5000.0,
        baseline_annual_taxable_income=250000.0
    )
    assert res.seeding_capital_transferred_zar == 10000.0
    assert res.vested_component_zar == 90000.0
    assert res.requested_withdrawal_gross_zar == 5000.0
    assert res.net_payout_zar > 0.0
    assert res.tax_directive_required is True

def test_tfsa_lifecycle_rules():
    # Compliant
    c_res = SARSStatutoryCalculator.evaluate_tfsa_lifecycle(30000.0, 100000.0)
    assert c_res.is_compliant is True
    assert c_res.statutory_penalty_tax_zar == 0.0

    # Excess annual contribution
    e_res = SARSStatutoryCalculator.evaluate_tfsa_lifecycle(40000.0, 100000.0)
    assert e_res.is_compliant is False
    assert e_res.annual_excess_zar == 4000.0
    assert e_res.statutory_penalty_tax_zar == 1600.0  # 40% of 4000

def test_nca_table1_affordability():
    res = SARSStatutoryCalculator.evaluate_nca_affordability(
        gross_monthly_income=15000.0,
        statutory_deductions=2500.0,
        declared_monthly_living_expenses=1200.0,  # below table 1 floor!
        existing_monthly_debt_repayments=3000.0,
        variable_debt_principal=100000.0,
        repo_rate_shock_bps=200
    )
    assert res.effective_living_expenses_zar > 1200.0  # Table 1 floor enforced
    assert res.is_solvent_under_shock is True

def test_matrimonial_accrual_and_insolvency():
    accrual = SouthAfricanMatrimonialEngine.calculate_matrimonial_accrual(
        spouse_a_name="Sipho",
        spouse_b_name="Lerato",
        spouse_a_final_assets=200000.0,
        spouse_a_final_liabilities=50000.0,
        spouse_b_final_assets=500000.0,
        spouse_b_final_liabilities=100000.0,
        cpi_at_commencement=100.0,
        cpi_at_dissolution=120.0
    )
    assert accrual.payable_claim_zar > 0.0
    assert accrual.claimant_spouse == "Sipho"

    # Section 21 insolvency risk
    s21 = SouthAfricanMatrimonialEngine.evaluate_section_21_insolvency_contagion(
        insolvent_spouse_name="Sipho",
        solvent_spouse_name="Lerato",
        marital_regime="ANC_WITH_ACCRUAL",
        solvent_spouse_total_assets=400000.0,
        solvent_spouse_proven_independent_assets=150000.0
    )
    assert s21.at_risk_unproven_assets_zar == 250000.0
    assert s21.contagion_severity == "HIGH"

def test_section_11f_and_carryover():
    res = SARSStatutoryCalculator.calculate_section_11f(
        annual_remuneration=300000.0,
        taxable_income_pre_11f=300000.0,
        actual_contributions=90000.0,  # exceeds 27.5% (R82,500)
        carried_over_disallowed_prior=5000.0
    )
    assert res.allowable_deduction_zar == 82500.0  # 27.5% of R300k
    assert res.disallowed_excess_carryover_zar == 12500.0  # (90k + 5k) - 82.5k
    assert res.effective_tax_saving_estimate_zar > 0.0

def test_section_10_1_i_interest_arbitrage():
    res = SARSStatutoryCalculator.evaluate_interest_tax_arbitrage(
        gross_annual_interest_earned=35000.0,
        age=35,
        marginal_tax_rate=0.36
    )
    assert res["statutory_exemption_cap_zar"] == 23800.0
    assert res["exempt_interest_zar"] == 23800.0
    assert res["taxable_interest_zar"] == 11200.0
    assert res["relocation_recommended"] is True

