import numpy as np
import pandas as pd
from src.brain.unsupervised import UnsupervisedBehavioralEngine
from src.brain.bicameral_brain import BicameralCognitiveCore
from src.ml.forecaster import CashFlowQuantileForecaster
from src.rl.policy_engine import ConstrainedRLPolicyEngine
from src.rag.web_context import RealTimeWebContextEngine
from src.ml.synthetic_data import generate_south_african_gig_history
from src.brain.naive_engine import NaiveStateEngine

def test_unsupervised_archetype_discovery():
    engine = UnsupervisedBehavioralEngine()
    feat = np.array([0.65, 0.40, 0.72, 0.62, 0.28], dtype=np.float32)

    archetype = engine.discover_archetype(feat)
    assert "archetype_name" in archetype
    assert "description" in archetype
    assert archetype["cluster_id"] in [0, 1, 2, 3]

def test_deep_autoencoder_anomalies():
    engine = UnsupervisedBehavioralEngine()
    normal_feat = np.array([0.25, 0.22, 0.15, 0.30, 0.15], dtype=np.float32)
    res_normal = engine.detect_deep_anomalies(normal_feat)
    assert "reconstruction_loss" in res_normal
    assert "latent_representation" in res_normal

    # Extreme anomalous point
    extreme_feat = np.array([0.98, 0.95, 0.99, 0.95, 0.90], dtype=np.float32)
    res_extreme = engine.detect_deep_anomalies(extreme_feat)
    assert res_extreme["reconstruction_loss"] >= res_normal["reconstruction_loss"]

def test_bicameral_cognitive_core_decision_making():
    df_hist = generate_south_african_gig_history("TWIN_BRAIN_TEST", days=40, base_balance=1200.0)

    forecaster = CashFlowQuantileForecaster()
    rl_policy = ConstrainedRLPolicyEngine()
    unsupervised = UnsupervisedBehavioralEngine()
    rag = RealTimeWebContextEngine()

    core = BicameralCognitiveCore(
        forecaster=forecaster,
        rl_policy=rl_policy,
        unsupervised_engine=unsupervised,
        rag_engine=rag,
        naive_state_engine=NaiveStateEngine(),
    )

    decision = core.think_and_decide(
        twin_id="TWIN_BRAIN_TEST",
        current_balance=1200.0,
        df_history=df_hist,
        fixed_obligations_due=0.0,
        days_to_debit=7,
        language="isiZulu",
        wellness_data={
            "sleep_hours": 3.0,
            "energy": 2,
            "stress": 9,
            "mood": "Very low",
            "hour": 22,
            "day": "Monday",
        },
    )

    assert decision.twin_id == "TWIN_BRAIN_TEST"
    assert len(decision.inner_monologue) > 50
    assert "[LEFT BRAIN]" in decision.inner_monologue
    assert "[RIGHT BRAIN]" in decision.inner_monologue
    assert "[EXECUTIVE SYNTHESIS]" in decision.inner_monologue
    assert decision.decision_action in [
        "AUTONOMOUS_MICRO_SWEEP", "CASH_PRESERVATION_LOCK", "DEBT_SHOCK_AVOIDANCE"
    ]
    # Guardrail invariant: Sweep cannot exceed 10% of R1200 (i.e. R120.00)
    assert decision.recommended_sweep_zar <= 120.00
    assert decision.left_brain.analytical_score > 0.0
    assert decision.right_brain.intuitive_score > 0.0
    assert decision.behavioral_risk_level == "high"
    assert decision.behavioral_risk_score is not None
    assert decision.behavioral_recommendation
    assert decision.decision_action == "CASH_PRESERVATION_LOCK"
    assert decision.recommended_sweep_zar == 0.0
    assert "[NAIVE BRIDGE]" in decision.inner_monologue
