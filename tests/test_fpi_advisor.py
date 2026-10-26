import pytest
from src.wealth.k_model_nn import KModelNeuralAdvisor
from src.wealth.fpi_advisor import FPIProfessionalFinancialAdvisor

def test_k_model_neural_network_inference():
    advisor = KModelNeuralAdvisor()
    client_data = {
        "age": 29,
        "monthly_income_zar": 11500.0,
        "monthly_needs_zar": 5800.0,
        "emergency_savings_zar": 2500.0,
        "total_debt_zar": 38000.0,
        "net_wealth_zar": 25000.0,
        "marital_regime": "ANC_WITH_ACCRUAL",
        "has_valid_will": True,
        "dependents": 1,
        "rate_sensitivity_factor": 0.5,
        "risk_tolerance": 0.6,
        "is_gig_worker": True,
        "discretionary_leak_ratio": 0.18
    }
    pred = advisor.predict_client_vector(client_data)
    assert "asset_allocation" in pred
    alloc = pred["asset_allocation"]
    # Check asset allocation keys and percentages sum close to 100
    assert "equities_jse_global_pct" in alloc
    assert "fixed_income_bonds_pct" in alloc
    assert "real_estate_property_pct" in alloc
    assert "liquid_cash_buffer_pct" in alloc
    total_pct = sum(alloc.values())
    assert 99.0 <= total_pct <= 101.0
    assert "trust_structure_recommended" in pred
    assert "credit_distress_probability" in pred
    assert 0.0 <= pred["credit_distress_probability"] <= 1.0
    assert "estate_liquidity_shortfall_risk" in pred
    assert 0.0 <= pred["estate_liquidity_shortfall_risk"] <= 1.0

def test_fpi_advisor_cop_marriage_and_insolvency():
    advisor = FPIProfessionalFinancialAdvisor()
    review = advisor.conduct_full_fpi_review(
        client_id="ZA_COP_CLIENT",
        age=40,
        monthly_income_zar=15000.0,
        marital_regime="COP",
        has_will=False,
        has_dependents=3
    )
    assert review.marital_regime == "COP"
    assert review.will_status == "INTESTATE_RISK"
    assert len(review.fiduciary_responsibilities) >= 3
    assert len(review.co_responsibilities) >= 3
    assert review.fpi_code_of_ethics_compliance["Principle_1_Client_First"] is True
    # Verify statutory sanctions included
    statutes = [s["statute"] for s in review.sanctions_and_statutory_provisions]
    assert any("FAIS" in s for s in statutes)
    assert any("FICA" in s for s in statutes)
    assert any("Pension Funds" in s for s in statutes)
    assert any("National Credit Act" in s for s in statutes)

def test_fpi_advisor_anc_accrual_and_wills_act_s2b():
    advisor = FPIProfessionalFinancialAdvisor()
    review = advisor.conduct_full_fpi_review(
        client_id="ZA_DIVORCED_CLIENT",
        age=36,
        marital_regime="ANC_WITH_ACCRUAL",
        client_commencement_value_zar=10000.0,
        spouse_commencement_value_zar=20000.0,
        spouse_current_wealth_zar=250000.0,
        has_will=True,
        divorced_recently=True,
        has_dependents=2
    )
    assert review.will_status == "OUTDATED_POST_DIVORCE"
    assert review.estate_duty_calculation_zar == 0.0  # Under R3.5m abatement
    # RAG insights present
    assert len(review.economic_rag_insights) > 0
    # K-Model confidence scores present
    assert "trust_confidence" in review.k_model_confidence_scores
    assert "credit_risk_score" in review.k_model_confidence_scores
