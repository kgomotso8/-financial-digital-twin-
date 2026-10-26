from datetime import datetime, date
from decimal import Decimal
from typing import List, Optional, Dict, Any
from pydantic import BaseModel, Field

class TransactionRecord(BaseModel):
    transaction_id: str
    timestamp: datetime
    amount_zar: Decimal
    category: str  # 'gig_payout', 'fuel', 'groceries', 'airtime', 'rent_vehicle', 'stokvel'
    counterparty_token: str  # SHA-256 pseudonymized token
    running_balance_zar: Decimal

class ForecastHorizon(BaseModel):
    day: int
    predicted_date: str
    q_10_downside_zar: float
    q_50_median_zar: float
    q_90_upside_zar: float
    is_liquidity_dip: bool = False

class ForecastResult(BaseModel):
    twin_id: str
    generated_at: datetime
    horizons: List[ForecastHorizon]
    critical_dip_detected: bool
    days_to_dip: Optional[int] = None
    min_projected_balance_zar: float

class MicroSweepProposal(BaseModel):
    user_id: str
    current_liquid_balance: Decimal = Field(..., ge=Decimal('0.00'))
    proposed_micro_sweep: Decimal = Field(..., ge=Decimal('0.00'))
    days_to_next_fixed_debit: int = Field(..., ge=0)
    fixed_debit_amount_due: Decimal = Field(..., ge=Decimal('0.00'))

class GuardrailValidationResult(BaseModel):
    is_approved: bool
    requested_amount_zar: Decimal
    sanitized_amount_zar: Decimal
    rejection_or_clamp_reason: Optional[str] = None
    requires_step_up_2fa: bool = False
    projected_post_balance_zar: Decimal

class EconomicContextCitation(BaseModel):
    source_title: str
    source_url: str
    gazette_or_release_id: str
    published_date: str
    metric_name: str
    value_change: str
    relevance_explanation: str

class DigitalTwinState(BaseModel):
    twin_id: str
    user_pseudonym: str
    language_preference: str  # 'isiZulu', 'Sesotho', 'Afrikaans', 'English'
    liquid_balance_zar: float
    emergency_pocket_zar: float
    projected_30d_dip_day: Optional[int] = None
    safe_to_spend_daily_zar: float
    active_guardrail_status: str = "ENFORCED"
    rolling_baseline_living_wage: float = 0.0
    income_volatility_index: float = 0.0

class GroceryItemQuote(BaseModel):
    item_id: str
    item_name: str
    standard_unit: str  # e.g. "5kg", "2L", "1 loaf", "30-pack"
    classification: str  # "NEED" or "WANT"
    category: str  # "Staple Food", "Dairy", "Beverages", "Snacks", "Household", "Personal Care"
    prices_by_store: Dict[str, float]  # Store name -> Price in ZAR
    cheapest_store: str
    lowest_price_zar: float
    highest_price_zar: float
    price_variance_zar: float

class BasketComparisonResult(BaseModel):
    items: List[GroceryItemQuote]
    store_totals_zar: Dict[str, float]
    cheapest_store: str
    priciest_store: str
    potential_savings_zar: float
    total_needs_cost_zar: float
    total_wants_cost_zar: float
    wants_percentage_of_basket: float
    optimization_recommendation: str

class TillSlipItem(BaseModel):
    name: str
    price_zar: float
    classification: str  # "NEED" or "WANT"
    category: str
    reason: str
    alternative_suggestion: Optional[str] = None
    potential_saving_zar: float = 0.0

class TillSlipAnalysisResult(BaseModel):
    store_detected: str
    slip_date: Optional[str] = None
    total_spent_zar: float
    total_needs_zar: float
    total_wants_zar: float
    wants_percentage: float
    items: List[TillSlipItem]
    leakage_assessment: str
    recommended_sweep_from_savings_zar: float
    actionable_advice_vernacular: str

class LeftBrainSignal(BaseModel):
    analytical_score: float  # 0.0 to 1.0 (Rational/Risk Index)
    downside_dip_day: Optional[int]
    min_projected_balance_zar: float
    deterministic_sweep_ceiling_zar: float
    fixed_obligations_due_zar: float
    logic_summary: str
    survival_runway_weeks: float = 0.0

class RightBrainSignal(BaseModel):
    intuitive_score: float  # 0.0 to 1.0 (Contextual Empathy & Pattern Sensitivity)
    discovered_cluster_name: str
    cluster_description: str
    anomaly_detected: bool
    anomaly_severity: float  # 0.0 to 1.0
    macro_risk_factor: float
    creative_opportunity_summary: str

class CognitiveDecision(BaseModel):
    twin_id: str
    timestamp: datetime
    behavioral_archetype: str
    inner_monologue: str  # Stream of Consciousness / Thought Process
    decision_action: str  # "AUTONOMOUS_MICRO_SWEEP", "CASH_PRESERVATION_LOCK", "ARBITRAGE_CAPTURE", "DEBT_SHOCK_AVOIDANCE"
    recommended_sweep_zar: float
    safe_to_spend_daily_zar: float
    advice_vernacular: str
    left_brain: LeftBrainSignal
    right_brain: RightBrainSignal
    simulation_insight: Optional[str] = None
    behavioral_risk_level: Optional[str] = None
    behavioral_risk_score: Optional[float] = None
    behavioral_recommendation: Optional[str] = None
    behavioral_risk_trend: Optional[str] = None

class CreditFacility(BaseModel):
    facility_id: str
    facility_name: str
    facility_type: str  # 'CLOTHING_ACCOUNT', 'CREDIT_CARD', 'HOME_LOAN', 'PERSONAL_LOAN', 'VEHICLE_FINANCE'
    balance_zar: float
    interest_rate_apr: float  # e.g. 29.25% for clothing store card, 11.75% for bond
    monthly_installment_zar: float
    monthly_service_fee_zar: float = 60.00
    monthly_interest_cost_zar: float
    credit_life_insurance_fee_zar: float = 0.0

class DebtPayoffStrategy(BaseModel):
    total_debt_zar: float
    total_monthly_interest_bleed_zar: float
    total_monthly_installments_zar: float
    avalanche_order: List[str]  # Ordered by APR descending (kill highest interest first)
    months_to_debt_free: int
    interest_saved_via_avalanche_zar: float
    actionable_debt_rules: List[str]

class UtilityBill(BaseModel):
    utility_type: str  # 'ELECTRICITY', 'WATER', 'MUNICIPAL_RATES', 'FUNERAL_POLICY'
    monthly_cost_zar: float
    tariff_tier: str  # e.g. "Eskom Incline Block 1 (<350kWh)" vs "Block 2 (>350kWh)"
    annual_inflation_rate: float  # e.g. 12.7% for NERSA electricity
    optimization_recommendation: str
    recoverable_monthly_saving_zar: float

class MacroeconomicMetrics(BaseModel):
    sarb_repo_rate_pct: float = 8.25
    prime_lending_rate_pct: float = 11.75
    headline_cpi_pct: float = 5.30
    food_inflation_pct: float = 4.80
    vat_rate_pct: float = 15.00
    eskom_nersa_hike_pct: float = 12.72
    tfsa_annual_limit_zar: float = 36000.00
    sars_turnover_tax_threshold_zar: float = 1000000.00

class ComprehensiveFinancialPlan(BaseModel):
    twin_id: str
    generated_at: datetime
    behavioral_spending_archetype: str
    emergency_buffer_target_zar: float
    debt_strategy: DebtPayoffStrategy
    utilities_savings_identified_zar: float
    investment_recommendations: Dict[str, Any]
    tax_optimization_strategy: Dict[str, Any]
    estate_planning_roadmap: Dict[str, Any]
    priority_milestones: List[str]
    vernacular_summary: str

class FPIAdvisorAssessment(BaseModel):
    client_id: str
    marital_regime: str  # 'COP', 'ANC_WITHOUT_ACCRUAL', 'ANC_WITH_ACCRUAL', 'CUSTOMARY_POLYGYNOUS'
    will_status: str     # 'VALID_UPDATED', 'INTESTATE_RISK', 'OUTDATED_POST_DIVORCE'
    trust_structure_needed: bool
    fiduciary_responsibilities: List[str]
    co_responsibilities: List[str]
    estate_duty_calculation_zar: float
    capital_gains_tax_liability_zar: float
    sanctions_and_statutory_provisions: List[Dict[str, str]]
    credit_agreement_analysis: Dict[str, Any]
    asset_management_allocation: Dict[str, Any]
    fpi_code_of_ethics_compliance: Dict[str, bool]
    economic_rag_insights: List[Dict[str, str]]
    k_model_confidence_scores: Dict[str, float]
    advisory_recommendation: str
