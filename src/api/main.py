from decimal import Decimal
from pathlib import Path
from typing import Dict, Any, Optional, List, Union
from datetime import datetime
from fastapi import APIRouter, FastAPI, HTTPException, Header, Depends, status
from pydantic import BaseModel, Field

from src.core.config import settings
from src.core.models import (
    DigitalTwinState,
    ForecastResult,
    MicroSweepProposal,
    GuardrailValidationResult
)
from src.security.guardrails import DeterministicSafetyEngine
from src.security.popia import POPIAComplianceEngine
from src.api.auth import create_access_token, verify_jwt
from src.brain.naive_engine import naive_engine
from src.ml.synthetic_data import generate_south_african_gig_history
from src.ml.forecaster import CashFlowQuantileForecaster
from src.rl.policy_engine import ConstrainedRLPolicyEngine
from src.rag.web_context import RealTimeWebContextEngine
from src.voice.multilingual_service import MultilingualFinancialAssistant
from src.voice.gemini_client import call_gemini
from src.api.statutory_routes import router as statutory_router
from src.api.guardrail_routes import router as guardrail_router
from src.db.persistent_store import (
    create_user,
    delete_twin,
    get_user_by_email,
    get_twin,
    save_twin,
    verify_password,
)

# includes moved below


app = FastAPI(
    title=settings.APP_NAME,
    version=settings.APP_VERSION,
    description="Backend API for KGRINXT Financial Digital Twin (FNB App of the Year Hackathon)"
)
app.include_router(statutory_router)
app.include_router(guardrail_router)
# Auth router (signup/login)\nfrom fastapi import APIRouter, HTTPException, status\nfrom pydantic import BaseModel\nfrom typing import Optional\n\nauth_router = APIRouter(prefix="/api/v1/auth")\n\nclass SignUpRequest(BaseModel):\n    email: str\n    password: str\n    full_name: Optional[str] = None\n\n@auth_router.post("/signup")\ndef signup(request: SignUpRequest):\n    try:\n        user = create_user(email=request.email, password=request.password, full_name=request.full_name)\n    except ValueError as e:\n        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))\n    token = create_access_token({"sub": user["id"], "email": user["email"]})\n    return {"access_token": token, "token_type": "bearer"}\n\nclass LoginRequest(BaseModel):\n    email: str\n    password: str\n\n@auth_router.post("/login")\ndef login(request: LoginRequest):\n    user = get_user_by_email(request.email)\n    if not user or not verify_password(request.password, user["hashed_password"]):\n        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid credentials")\n    token = create_access_token({"sub": user["id"], "email": user["email"]})\n    return {"access_token": token, "token_type": "bearer"}\n\napp.include_router(auth_router)

# In-Memory Simulation Database (Simulating AWS Aurora / TimescaleDB in af-south-1)
# NOTE: Twin state is now persisted using TinyDB via ``src.db.persistent_store``.
# The remaining collections (transactions, forecasts, rl_states) remain in memory
# for the demo, but can be migrated similarly if needed.
DB: Dict[str, Any] = {
    "twins": {},
    "transactions": {},
    "forecasts": {},
    "rl_states": {}
}

auth_router = APIRouter(prefix="/api/v1/auth", tags=["Authentication"])


class SignUpRequest(BaseModel):
    email: str
    password: str
    full_name: Optional[str] = None


class LoginRequest(BaseModel):
    email: str
    password: str


@auth_router.post("/signup")
def signup(request: SignUpRequest):
    try:
        user = create_user(
            email=request.email,
            password=request.password,
            full_name=request.full_name,
        )
    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(exc),
        ) from exc
    token = create_access_token({"sub": user["id"], "email": user["email"]})
    return {"access_token": token, "token_type": "bearer"}


@auth_router.post("/login")
def login(request: LoginRequest):
    user = get_user_by_email(request.email)
    if not user or not verify_password(request.password, user["hashed_password"]):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid credentials",
        )
    token = create_access_token({"sub": user["id"], "email": user["email"]})
    return {"access_token": token, "token_type": "bearer"}


app.include_router(auth_router)

# The webhook module imports the in-memory DB; load it after DB initialization.
from src.api.whatsapp_routes import router as whatsapp_router

app.include_router(whatsapp_router)

# Singleton engines
forecaster = CashFlowQuantileForecaster()
rl_policy = ConstrainedRLPolicyEngine(min_buffer_zar=settings.MINIMUM_LIQUID_BUFFER_ZAR)
rag_engine = RealTimeWebContextEngine()
# Naïve middle layer

def get_or_create_twin(twin_id: str) -> DigitalTwinState:
    # Try to load persisted twin first
    twin = get_twin(twin_id)
    if twin is None:
        # Initialize realistic gig profile for demonstration
        df_hist = generate_south_african_gig_history(twin_id=twin_id, days=60, base_balance=920.0)
        DB["transactions"][twin_id] = df_hist
        twin_obj = DigitalTwinState(
            twin_id=twin_id,
            user_pseudonym=POPIAComplianceEngine.pseudonymize_identifier(twin_id),
            language_preference="isiZulu",
            liquid_balance_zar=920.00,
            emergency_pocket_zar=350.00,
            stokvel_pocket_zar=500.00,
            safe_to_spend_daily_zar=120.00,
            active_guardrail_status="ENFORCED_ZERO_TRUST"
        )
        # Persist the newly created twin
        save_twin(twin_obj.model_dump())
        DB["twins"][twin_id] = twin_obj
        naive_engine.update(twin_id, twin_obj)
        return twin_obj

    twin_obj = DigitalTwinState(**twin)
    DB["twins"][twin_id] = twin_obj
    if twin_id not in DB["transactions"]:
        df_hist = generate_south_african_gig_history(
            twin_id=twin_id, days=60, base_balance=twin_obj.liquid_balance_zar
        )
        DB["transactions"][twin_id] = df_hist
    naive_engine.update(twin_id, twin_obj)
    return twin_obj


@app.get("/api/v1/health")
def health_check():
    return {
        "status": "HEALTHY",
        "service": settings.APP_NAME,
        "version": settings.APP_VERSION,
        "cloud_region": settings.AWS_REGION,
        "popia_status": "COMPLIANT_LOCAL_RESIDENCY",
        "guardrails_active": True,
        "timestamp": datetime.utcnow().isoformat() + "Z"
    }


@app.get("/api/v1/twin/{twin_id}", response_model=DigitalTwinState)
def get_twin_state(twin_id: str, token: dict = Depends(verify_jwt)):
    twin = get_or_create_twin(twin_id)
    return twin

@app.get("/api/v1/twin/{twin_id}/naive")
def get_naive_state(twin_id: str, token: dict = Depends(verify_jwt)):
    """Return the naive snapshot for *twin_id* (balance, emergency pocket, timestamp)."""
    return naive_engine.get(twin_id)


@app.get("/api/v1/twin/{twin_id}/forecast", response_model=ForecastResult)
def run_30_day_forecast(twin_id: str, token: dict = Depends(verify_jwt)):
    twin = get_or_create_twin(twin_id)
    df_hist = DB["transactions"].get(twin_id)
    
    # Train forecaster if history exists
    if df_hist is not None and len(df_hist) > 20:
        feats, targets = forecaster.extract_features_and_targets(df_hist)
        forecaster.fit(feats, targets)

    forecast_res = forecaster.predict_30_day_trajectory(
        twin_id=twin_id,
        current_balance=twin.liquid_balance_zar,
        last_7_days_mean=850.0,
        last_7_days_std=210.0
    )
    
    # Update twin dip day
    twin.projected_30d_dip_day = forecast_res.days_to_dip
    DB["forecasts"][twin_id] = forecast_res
    return forecast_res


class RLActionRequest(BaseModel):
    days_to_next_fixed_debit: int = 5
    fixed_debit_amount_due: float = 0.0

@app.post("/api/v1/twin/{twin_id}/rl-action")
def execute_rl_and_guardrail_action(twin_id: str, payload: RLActionRequest, token: dict = Depends(verify_jwt)):
    twin = get_or_create_twin(twin_id)
    days_to_dip = twin.projected_30d_dip_day or 14

    # 1. Run RL Policy Engine
    rl_recommendation = rl_policy.evaluate_policy(
        current_balance=twin.liquid_balance_zar,
        q10_downside=twin.liquid_balance_zar * 0.75,
        days_to_dip=days_to_dip,
        macro_shock_factor=1.12
    )

    # 2. Pass RL proposed sweep to Deterministic Guardrails
    proposal = MicroSweepProposal(
        user_id=twin_id,
        current_liquid_balance=Decimal(str(twin.liquid_balance_zar)),
        proposed_micro_sweep=Decimal(str(rl_recommendation["proposed_micro_sweep_zar"])),
        days_to_next_fixed_debit=payload.days_to_next_fixed_debit,
        fixed_debit_amount_due=Decimal(str(payload.fixed_debit_amount_due))
    )

    guardrail_decision = DeterministicSafetyEngine.evaluate_sweep(proposal)

    # 3. Apply state mutation only if approved by guardrails
    if guardrail_decision.is_approved:
        approved_sweep = float(guardrail_decision.sanitized_amount_zar)
        twin.liquid_balance_zar = round(twin.liquid_balance_zar - approved_sweep, 2)
        twin.emergency_pocket_zar = round(twin.emergency_pocket_zar + approved_sweep, 2)
        twin.safe_to_spend_daily_zar = rl_recommendation["recommended_daily_safe_to_spend_zar"]
        # Update naive snapshot after mutation
        naive_engine.update(twin_id, twin)

    return {
        "rl_policy_recommendation": rl_recommendation,
        "guardrail_validation": guardrail_decision.model_dump(),
        "updated_twin_state": twin.model_dump()
    }


class MacroImpactRequest(BaseModel):
    daily_km: float = 160.0
    litres_per_100km: float = 7.2

@app.post("/api/v1/context/fuel-shock")
def calculate_macro_fuel_shock(payload: MacroImpactRequest):
    return rag_engine.calculate_fuel_shock_impact(
        daily_km=payload.daily_km,
        litres_per_100km=payload.litres_per_100km
    )


@app.get("/api/v1/context/transit-alternative")
def evaluate_transit_alternative(trip_km: float = 45.0):
    return rag_engine.evaluate_transit_alternative(trip_distance_km=trip_km)


class VernacularQueryRequest(BaseModel):
    twin_id: str
    query_text: str
    language: Optional[str] = "isiZulu"

@app.post("/api/v1/voice/query")
def process_vernacular_query(payload: VernacularQueryRequest, token: dict = Depends(verify_jwt)):
    twin = get_or_create_twin(payload.twin_id)
    parsed = MultilingualFinancialAssistant.parse_vernacular_query(payload.query_text)
    
    # Generate contextual vernacular response based on intent
    intent = parsed["detected_intent"]
    if intent == "check_balance":
        msg = MultilingualFinancialAssistant.generate_vernacular_message(
            payload.language,
            "balance_report",
            balance=twin.liquid_balance_zar,
            emergency=twin.emergency_pocket_zar
        )
    elif intent == "fuel_check":
        msg = MultilingualFinancialAssistant.generate_vernacular_message(
            payload.language,
            "fuel_alert"
        )
    elif intent == "trigger_sweep":
        msg = MultilingualFinancialAssistant.generate_vernacular_message(
            payload.language,
            "sweep_approved",
            sweep=42.00,
            balance=twin.liquid_balance_zar - 42.00
        )
    else:
        # Fallback: invoke Gemini for free‑form queries
        try:
            msg = call_gemini(payload.query_text)
        except Exception as exc:
            # If Gemini fails, revert to a generic greeting with error note
            msg = MultilingualFinancialAssistant.generate_vernacular_message(
                payload.language,
                "greeting",
            ) + f" (LLM error: {exc})"

    return {
        "parsed_metadata": parsed,
        "vernacular_response_text": msg,
        "audio_stream_codec": "Opus @ 12kbps (PWA Stream Ready)"
    }


@app.delete("/api/v1/twin/{twin_id}")
def delete_my_twin(twin_id: str, token: dict = Depends(verify_jwt)):
    """
    1-Click POPIA Section 14/24 Cascading Deletion
    """
    result = POPIAComplianceEngine.execute_delete_my_twin(twin_id, DB)
    delete_twin(twin_id)
    naive_engine.delete(twin_id)
    return result


# ----------------- GROCERIES & TILL SLIP ENDPOINTS -----------------
from src.groceries.grocery_engine import GroceryPriceAndSlipEngine
from src.core.models import BasketComparisonResult, TillSlipAnalysisResult

class BasketCompareRequest(BaseModel):
    item_ids: List[str]

@app.get("/api/v1/groceries/catalog")
def get_grocery_catalog():
    return GroceryPriceAndSlipEngine.get_all_catalog_items()

@app.post("/api/v1/groceries/compare", response_model=BasketComparisonResult)
def compare_grocery_basket(payload: BasketCompareRequest):
    return GroceryPriceAndSlipEngine.compare_grocery_basket(payload.item_ids)

class TillSlipAnalyzeRequest(BaseModel):
    receipt_text: str
    language: Optional[str] = "isiZulu"

@app.post("/api/v1/groceries/analyze-till-slip", response_model=TillSlipAnalysisResult)
def analyze_till_slip_endpoint(payload: TillSlipAnalyzeRequest):
    return GroceryPriceAndSlipEngine.parse_and_analyze_till_slip(
        receipt_text=payload.receipt_text,
        language=payload.language or "isiZulu"
    )


# ----------------- BICAMERAL COGNITIVE BRAIN ENDPOINTS -----------------
from src.brain.unsupervised import UnsupervisedBehavioralEngine
from src.brain.bicameral_brain import BicameralCognitiveCore
from src.core.models import CognitiveDecision

unsupervised_engine = UnsupervisedBehavioralEngine()
brain_core = BicameralCognitiveCore(
    forecaster=forecaster,
    rl_policy=rl_policy,
    unsupervised_engine=unsupervised_engine,
    rag_engine=rag_engine
)

class BrainThinkRequest(BaseModel):
    fixed_obligations_due: float = 0.0
    days_to_debit: int = 7
    language: Optional[str] = "isiZulu"
    wellness_data: Optional["WellnessCheckIn"] = None


class WellnessCheckIn(BaseModel):
    sleep_hours: float = Field(ge=0.0, le=24.0)
    energy: int = Field(ge=0, le=10)
    stress: int = Field(ge=0, le=10)
    mood: str = Field(min_length=1, max_length=40)
    hour: int = Field(ge=0, le=23)
    day: Union[str, int]

@app.post("/api/v1/twin/{twin_id}/think", response_model=CognitiveDecision)
def trigger_brain_cognitive_cycle(twin_id: str, payload: BrainThinkRequest):
    twin = get_or_create_twin(twin_id)
    df_hist = DB["transactions"].get(twin_id)

    decision = brain_core.think_and_decide(
        twin_id=twin_id,
        current_balance=twin.liquid_balance_zar,
        df_history=df_hist,
        fixed_obligations_due=payload.fixed_obligations_due,
        days_to_debit=payload.days_to_debit,
        language=payload.language or twin.language_preference,
        wellness_data=(
            payload.wellness_data.model_dump()
            if payload.wellness_data is not None
            else None
        ),
    )

    # If decision proposed an autonomous sweep, update twin state
    if decision.decision_action == "AUTONOMOUS_MICRO_SWEEP" and decision.recommended_sweep_zar > 0:
        sweep_amt = decision.recommended_sweep_zar
        twin.liquid_balance_zar = round(twin.liquid_balance_zar - sweep_amt, 2)
        twin.emergency_pocket_zar = round(twin.emergency_pocket_zar + sweep_amt, 2)

    twin.safe_to_spend_daily_zar = decision.safe_to_spend_daily_zar
    return decision

@app.get("/api/v1/twin/{twin_id}/brain-state", response_model=CognitiveDecision)
def get_current_brain_state(twin_id: str):
    twin = get_or_create_twin(twin_id)
    df_hist = DB["transactions"].get(twin_id)

    return brain_core.think_and_decide(
        twin_id=twin_id,
        current_balance=twin.liquid_balance_zar,
        df_history=df_hist,
        fixed_obligations_due=0.0,
        days_to_debit=7,
        language=twin.language_preference
    )


# ----------------- MACRO WEALTH, DEBT & FINANCIAL PLANNING ENDPOINTS -----------------
from src.wealth.macro_indicators import MacroeconomicIndicatorEngine
from src.wealth.debt_manager import SouthAfricanDebtManager
from src.wealth.financial_planner import HolisticFinancialAndEstatePlanner
from src.core.models import (
    MacroeconomicMetrics,
    DebtPayoffStrategy,
    ComprehensiveFinancialPlan
)

@app.get("/api/v1/wealth/macro-dashboard", response_model=MacroeconomicMetrics)
def get_macroeconomic_dashboard():
    return MacroeconomicIndicatorEngine.get_live_metrics()

class RateSensitivityRequest(BaseModel):
    home_loan_balance_zar: float = 750000.0
    vehicle_finance_balance_zar: float = 160000.0
    rate_change_basis_points: int = 50

@app.post("/api/v1/wealth/rate-sensitivity")
def evaluate_rate_sensitivity(payload: RateSensitivityRequest):
    return MacroeconomicIndicatorEngine.calculate_interest_rate_sensitivity(
        home_loan_balance_zar=payload.home_loan_balance_zar,
        vehicle_finance_balance_zar=payload.vehicle_finance_balance_zar,
        rate_change_basis_points=payload.rate_change_basis_points
    )

@app.get("/api/v1/wealth/debt-strategy", response_model=DebtPayoffStrategy)
def get_debt_avalanche_strategy(extra_payment_zar: float = 350.0):
    portfolio = SouthAfricanDebtManager.get_sample_driver_credit_portfolio()
    return SouthAfricanDebtManager.calculate_debt_avalanche_strategy(
        facilities=portfolio,
        extra_monthly_repayment_zar=extra_payment_zar
    )

@app.get("/api/v1/twin/{twin_id}/financial-plan", response_model=ComprehensiveFinancialPlan)
def get_comprehensive_financial_plan(twin_id: str):
    twin = get_or_create_twin(twin_id)
    return HolisticFinancialAndEstatePlanner.generate_comprehensive_plan(
        twin_id=twin_id,
        liquid_balance=twin.liquid_balance_zar,
        monthly_inflow_estimate=8500.0,
        monthly_needs_estimate=4200.0,
        behavioral_archetype="The High-Stamina Night Hawk",
        language=twin.language_preference
    )

# ----------------- FPI ADVISOR & K-MODEL NEURAL NETWORK ENDPOINTS -----------------
from src.wealth.fpi_advisor import FPIProfessionalFinancialAdvisor
from src.wealth.k_model_nn import KModelNeuralAdvisor
from src.core.models import FPIAdvisorAssessment

fpi_advisor_engine = FPIProfessionalFinancialAdvisor()
k_model_engine = KModelNeuralAdvisor()

class FPIReviewRequest(BaseModel):
    client_id: str = "ZA_DRIVER_9842"
    age: int = 34
    monthly_income_zar: float = 12500.0
    monthly_needs_zar: float = 6800.0
    liquid_savings_zar: float = 4200.0
    total_debt_zar: float = 45000.0
    property_assets_zar: float = 0.0
    investments_zar: float = 15000.0
    marital_regime: str = "ANC_WITH_ACCRUAL"
    spouse_commencement_value_zar: float = 0.0
    client_commencement_value_zar: float = 0.0
    spouse_current_wealth_zar: float = 80000.0
    has_will: bool = False
    will_last_updated_years_ago: float = 0.0
    divorced_recently: bool = False
    has_dependents: int = 2
    is_self_employed_gig: bool = True

@app.post("/api/v1/fpi/review", response_model=FPIAdvisorAssessment)
def execute_fpi_review(payload: FPIReviewRequest):
    return fpi_advisor_engine.conduct_full_fpi_review(
        client_id=payload.client_id,
        age=payload.age,
        monthly_income_zar=payload.monthly_income_zar,
        monthly_needs_zar=payload.monthly_needs_zar,
        liquid_savings_zar=payload.liquid_savings_zar,
        total_debt_zar=payload.total_debt_zar,
        property_assets_zar=payload.property_assets_zar,
        investments_zar=payload.investments_zar,
        marital_regime=payload.marital_regime,
        spouse_commencement_value_zar=payload.spouse_commencement_value_zar,
        client_commencement_value_zar=payload.client_commencement_value_zar,
        spouse_current_wealth_zar=payload.spouse_current_wealth_zar,
        has_will=payload.has_will,
        will_last_updated_years_ago=payload.will_last_updated_years_ago,
        divorced_recently=payload.divorced_recently,
        has_dependents=payload.has_dependents,
        is_self_employed_gig=payload.is_self_employed_gig
    )

@app.post("/api/v1/k-model/predict")
def predict_k_model(client_data: Dict[str, Any]):
    return k_model_engine.predict_client_vector(client_data)





from fastapi.staticfiles import StaticFiles

app.mount(
    "/",
    StaticFiles(
        directory=str(Path(__file__).resolve().parents[2] / "frontend" / "static"),
        html=True,
    ),
    name="static",
)
