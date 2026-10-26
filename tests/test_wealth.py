from src.wealth.macro_indicators import MacroeconomicIndicatorEngine
from src.wealth.debt_manager import SouthAfricanDebtManager
from src.wealth.financial_planner import HolisticFinancialAndEstatePlanner

def test_macro_indicators_and_rate_sensitivity():
    metrics = MacroeconomicIndicatorEngine.get_live_metrics()
    assert metrics.sarb_repo_rate_pct == 8.25
    assert metrics.prime_lending_rate_pct == 11.75
    assert metrics.vat_rate_pct == 15.00
    assert metrics.tfsa_annual_limit_zar == 36000.00

    # Sensitivity test: 50 bps rate hike
    sens = MacroeconomicIndicatorEngine.calculate_interest_rate_sensitivity(
        home_loan_balance_zar=800000.0,
        vehicle_finance_balance_zar=150000.0,
        rate_change_basis_points=50
    )
    assert sens["total_monthly_debt_impact_zar"] > 0.0
    assert sens["bond_monthly_delta_zar"] > 0.0
    assert sens["vehicle_monthly_delta_zar"] > 0.0

def test_electricity_block_tariff():
    res = MacroeconomicIndicatorEngine.evaluate_electricity_incline_block_tariff(monthly_kwh=480.0)
    assert res["total_kwh_consumed"] == 480.0
    assert res["block_1_subsidized_kwh"] == 350.0
    assert res["block_2_punitive_kwh"] == 130.0
    assert res["block_2_tariff_penalty_zar"] > 0.0

def test_debt_avalanche_strategy():
    portfolio = SouthAfricanDebtManager.get_sample_driver_credit_portfolio()
    strategy = SouthAfricanDebtManager.calculate_debt_avalanche_strategy(portfolio, extra_monthly_repayment_zar=350.0)

    assert len(strategy.avalanche_order) == 3
    # Top priority must be Truworths/TFG store card (29.25%)
    assert "Clothing Store" in strategy.avalanche_order[0]
    assert strategy.total_monthly_interest_bleed_zar > 0.0
    assert strategy.interest_saved_via_avalanche_zar > 0.0

def test_comprehensive_financial_and_estate_plan():
    plan = HolisticFinancialAndEstatePlanner.generate_comprehensive_plan(
        twin_id="TEST_WEALTH_TWIN",
        liquid_balance=1250.0,
        monthly_inflow_estimate=9000.0,
        monthly_needs_estimate=4500.0,
        behavioral_archetype="The High-Stamina Night Hawk",
        language="isiZulu"
    )

    assert plan.emergency_buffer_target_zar == 13500.00  # 3 months of R4500
    assert "tier_2_tax_free_savings" in plan.investment_recommendations
    assert "sars_turnover_tax_for_micro_business" in plan.tax_optimization_strategy
    assert "valid_will_and_testament" in plan.estate_planning_roadmap
    assert len(plan.priority_milestones) >= 4
    assert "isiZulu" in plan.vernacular_summary or "R" in plan.vernacular_summary
