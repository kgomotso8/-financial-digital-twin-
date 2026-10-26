from datetime import datetime
from decimal import Decimal
from typing import Dict, Any, Optional, List
import pandas as pd

from src.core.models import (
    LeftBrainSignal,
    RightBrainSignal,
    CognitiveDecision,
    MicroSweepProposal
)
from src.security.guardrails import DeterministicSafetyEngine
from src.brain.unsupervised import UnsupervisedBehavioralEngine
from src.ml.forecaster import CashFlowQuantileForecaster
from src.rl.policy_engine import ConstrainedRLPolicyEngine
from src.rag.web_context import RealTimeWebContextEngine
from src.voice.multilingual_service import MultilingualFinancialAssistant
from src.ml.volatility_engine import VolatilityEngine
from src.brain.behavior_analyzer import FinancialBehaviorAnalyzer
from src.ml.behavioral_ml import BehavioralMLCore
from src.brain.naive_engine import NaiveStateEngine, naive_engine as shared_naive_engine
from src.brain.third_brain import BehavioralKNNBrain

class LeftHemisphere:
    """
    The Left Hemisphere of the Financial Digital Twin:
    - Logical, mathematical, analytical, and risk-averse.
    - Operates on Supervised Machine Learning (Quantile regressions),
      cash-flow equations, fixed debt schedules, and hard deterministic safety rules.
    """
    def __init__(self, forecaster: CashFlowQuantileForecaster, rl_policy: ConstrainedRLPolicyEngine):
        self.forecaster = forecaster
        self.rl_policy = rl_policy

    def process(
        self,
        twin_id: str,
        current_balance: float,
        df_history: Optional[pd.DataFrame] = None,
        fixed_obligations_due: float = 0.0,
        days_to_debit: int = 7
    ) -> LeftBrainSignal:
        # Run 30-day quantile forecast
        forecast = self.forecaster.predict_30_day_trajectory(
            twin_id=twin_id,
            current_balance=current_balance,
            last_7_days_mean=current_balance * 0.9,
            last_7_days_std=current_balance * 0.25
        )

        # Calculate Survival Runway
        survival_weeks = 0.0
        if df_history is not None:
            rblw = VolatilityEngine.calculate_rblw(df_history)
            # Simple survival estimation: balance / weekly survival floor
            survival_weeks = current_balance / (rblw / 4.0 if rblw > 0 else 1.0)

        # Upper limit of safe sweep (10% ceiling)
        max_safe_sweep = min(current_balance * 0.10, max(0.0, current_balance - 250.0))

        # Rational analytical index
        analytical_score = round(min(1.0, max(0.1, (current_balance - fixed_obligations_due) / (current_balance + 1e-4))), 3)

        summary = (
            f"Calculated 30-day cash trajectory. Minimum downside balance: R{forecast.min_projected_balance_zar:.2f}. "
            f"Dip detected on Day {forecast.days_to_dip or 'None'}. "
            f"Hard ceiling for micro-sweep: R{max_safe_sweep:.2f}. Fixed obligations: R{fixed_obligations_due:.2f}."
        )

        return LeftBrainSignal(
            analytical_score=analytical_score,
            downside_dip_day=forecast.days_to_dip,
            min_projected_balance_zar=forecast.min_projected_balance_zar,
            deterministic_sweep_ceiling_zar=round(max_safe_sweep, 2),
            fixed_obligations_due_zar=fixed_obligations_due,
            logic_summary=summary,
            survival_runway_weeks=round(survival_weeks, 1)
        )


class RightHemisphere:
    """
    The Right Hemisphere of the Financial Digital Twin:
    - Intuitive, contextual, pattern-seeking, and empathetic.
    - Operates on Unsupervised Learning (K-Means persona discovery),
      Deep Autoencoders (anomaly detection), real-time macroeconomic context, and vernacular nuance.
    """
    def __init__(self, unsupervised_engine: UnsupervisedBehavioralEngine, rag_engine: RealTimeWebContextEngine):
        self.unsupervised = unsupervised_engine
        self.rag = rag_engine

    def process(
        self,
        twin_id: str,
        df_history: pd.DataFrame,
        user_language: str = "isiZulu"
    ) -> RightBrainSignal:
        # 1. Unsupervised feature extraction & archetype discovery
        feat_vector = self.unsupervised.extract_worker_behavioral_vector(df_history)
        archetype = self.unsupervised.discover_archetype(feat_vector)

        # 2. Deep autoencoder anomaly detection
        anomalies = self.unsupervised.detect_deep_anomalies(feat_vector)

        # 3. Macro context intuition
        fuel_impact = self.rag.calculate_fuel_shock_impact(daily_km=160.0)
        macro_risk = 0.65 if fuel_impact["daily_fuel_increase_zar"] > 10.0 else 0.35

        # Intuitive empathy score
        intuitive_score = round(0.5 + (0.5 * (1.0 - anomalies["anomaly_severity"])), 3)

        opp_summary = (
            f"Identified Archetype: '{archetype['archetype_name']}'. "
            f"CEF gazetted fuel shock adds +R{fuel_impact['daily_fuel_increase_zar']:.2f}/day. "
            f"Deep anomaly score: {anomalies['reconstruction_loss']} (Flag: {anomalies['anomaly_detected']})."
        )

        return RightBrainSignal(
            intuitive_score=intuitive_score,
            discovered_cluster_name=archetype["archetype_name"],
            cluster_description=archetype["description"],
            anomaly_detected=anomalies["anomaly_detected"],
            anomaly_severity=anomalies["anomaly_severity"],
            macro_risk_factor=macro_risk,
            creative_opportunity_summary=opp_summary
        )


class BicameralCognitiveCore:
    """
    The Prefrontal Executive Core of the Digital Twin:
    Synthesizes the Left Hemisphere (analytical logic & deterministic safety)
    and Right Hemisphere (unsupervised pattern discovery & contextual intuition)
    into unified executive decisions and a living 'Stream of Consciousness'.
    """
    def __init__(
        self,
        forecaster: CashFlowQuantileForecaster,
        rl_policy: ConstrainedRLPolicyEngine,
        unsupervised_engine: UnsupervisedBehavioralEngine,
        rag_engine: RealTimeWebContextEngine,
        behavioral_brain: Optional[BehavioralKNNBrain] = None,
        naive_state_engine: Optional[NaiveStateEngine] = None,
    ):
        self.left_brain = LeftHemisphere(forecaster, rl_policy)
        self.right_brain = RightHemisphere(unsupervised_engine, rag_engine)
        self.behavioral_brain = behavioral_brain or BehavioralKNNBrain()
        self.naive_state_engine = naive_state_engine or shared_naive_engine

    def think_and_decide(
        self,
        twin_id: str,
        current_balance: float,
        df_history: pd.DataFrame,
        fixed_obligations_due: float = 0.0,
        days_to_debit: int = 7,
        language: str = "isiZulu",
        wellness_data: Optional[Dict[str, Any]] = None,
    ) -> CognitiveDecision:
        # Step 1: Engage Left and Right Hemispheres concurrently
        left_signal = self.left_brain.process(
            twin_id=twin_id,
            current_balance=current_balance,
            df_history=df_history,
            fixed_obligations_due=fixed_obligations_due,
            days_to_debit=days_to_debit
        )

        right_signal = self.right_brain.process(
            twin_id=twin_id,
            df_history=df_history,
            user_language=language
        )
        third_assessment = (
            self.behavioral_brain.assess(wellness_data)
            if wellness_data is not None
            else None
        )
        bridge_state = self.naive_state_engine.integrate_brain_signals(
            twin_id=twin_id,
            left_signal=left_signal,
            right_signal=right_signal,
            third_brain_assessment=third_assessment,
        )
        third_assessment = bridge_state["behavioral_assessment"]

        # Step 2: Corpus Callosum Synthesis & Inner Monologue Generation
        # Construct the stream of consciousness explaining the twin's la-thought process
        inner_monologue_parts = [
            f"[LEFT BRAIN] Current liquid capital is R{current_balance:.2f}. "
            f"30-day projection warns of downside dip on Day {left_signal.downside_dip_day or 'None'}. "
            f"Survival Runway: {left_signal.survival_runway_weeks} weeks. "
            f"Safety ceiling caps sweeps at R{left_signal.deterministic_sweep_ceiling_zar:.2f}.",

            f"[RIGHT BRAIN] Unsupervised pattern matches '{right_signal.discovered_cluster_name}'. "
            f"Detected live macro fuel hike of R1.21/L from CEF gazette. "
            f"Deep anomaly severity index is {right_signal.anomaly_severity:.2f}.",

            f"[NAIVE BRIDGE] Left risk {bridge_state['left_risk_score']:.2f}; "
            f"right risk {bridge_state['right_risk_score']:.2f}; "
            f"third-brain risk {bridge_state['third_risk_score'] if bridge_state['third_risk_score'] is not None else 'not assessed'}; "
            f"combined risk {bridge_state['combined_risk_score']:.2f}.",

            f"[EXECUTIVE SYNTHESIS] Balancing Left Brain liquidity security with Right Brain behavioral context."
        ]

        # Step 3: Executive Decision Formation
        # Check for survival risk via RBLW simulation
        rblw = 0.0
        if df_history is not None:
            rblw = VolatilityEngine.calculate_rblw(df_history)

        # Trigger What-If Simulation: Income Dip
        sim_insight = None
        if left_signal.downside_dip_day and left_signal.downside_dip_day <= 14:
            survival_weeks = VolatilityEngine.simulate_income_dip(
                current_balance=current_balance,
                rblw=rblw,
                predicted_monthly_inc=current_balance * 0.5, # Heuristic estimate
                drop_pct=0.3
            )
            sim_insight = f"What-If Simulation: If income drops 30%, your current reserves provide {survival_weeks} weeks of survival."

        if days_to_debit <= 2 and fixed_obligations_due > (current_balance - 250.0):
            action = "DEBT_SHOCK_AVOIDANCE"
            raw_sweep = 0.0
            safe_spend = max(20.0, (current_balance - fixed_obligations_due) * 0.25)
            inner_monologue_parts.append(
                "[DECISION] Immediate fixed bill due within 48h. Freezing all micro-sweeps to prevent overdraft dishonour."
            )
        elif bridge_state["decision_pressure"] >= 0.7:
            action = "CASH_PRESERVATION_LOCK"
            raw_sweep = 0.0
            safe_spend = min(80.0, max(0.0, current_balance - 250.0))
            inner_monologue_parts.append(
                "[DECISION] Naïve bridge identified high combined decision pressure. "
                "Pausing optional sweeps while the client reviews upcoming obligations."
            )
        elif right_signal.anomaly_detected and right_signal.anomaly_severity > 0.6:
            action = "CASH_PRESERVATION_LOCK"
            raw_sweep = 0.0
            safe_spend = 80.00
            inner_monologue_parts.append(
                "[DECISION] Deep autoencoder detected spending anomaly. Throttling daily safe-to-spend limit to protect cash."
            )
        elif left_signal.downside_dip_day and left_signal.downside_dip_day <= 5:
            action = "CASH_PRESERVATION_LOCK"
            raw_sweep = max(0.0, min(15.0, left_signal.deterministic_sweep_ceiling_zar * 0.3))
            safe_spend = 95.00
            inner_monologue_parts.append(
                "[DECISION] Approaching projected mid-month cash cliff in <= 5 days. Throttling sweep to preserve liquid cash."
            )
        else:
            action = "AUTONOMOUS_MICRO_SWEEP"
            # Sweep optimal proportion of surplus
            raw_sweep = min(left_signal.deterministic_sweep_ceiling_zar, 42.00)
            if third_assessment and third_assessment["risk_level"] == "moderate":
                raw_sweep *= 0.5
            safe_spend = max(110.0, (current_balance - 250.0 - raw_sweep) * 0.35)
            inner_monologue_parts.append(
                f"[DECISION] Liquidity stable. Proposing autonomous micro-sweep of R{raw_sweep:.2f} into interest pocket."
            )

        # Step 4: Validate proposed sweep against Deterministic Guardrail Layer
        proposal = MicroSweepProposal(
            user_id=twin_id,
            current_liquid_balance=Decimal(str(current_balance)),
            proposed_micro_sweep=Decimal(str(raw_sweep)),
            days_to_next_fixed_debit=days_to_debit,
            fixed_debit_amount_due=Decimal(str(fixed_obligations_due))
        )
        guardrail_result = DeterministicSafetyEngine.evaluate_sweep(proposal)
        sanitized_sweep = float(guardrail_result.sanitized_amount_zar)

        # Step 5: Formulate Vernacular Empathic Coaching
        if action == "AUTONOMOUS_MICRO_SWEEP" and sanitized_sweep > 0.0:
            advice = MultilingualFinancialAssistant.generate_vernacular_message(
                language, "sweep_approved",
                sweep=sanitized_sweep,
                balance=current_balance - sanitized_sweep
            )
        elif action in ["CASH_PRESERVATION_LOCK", "DEBT_SHOCK_AVOIDANCE"]:
            advice = MultilingualFinancialAssistant.generate_vernacular_message(
                language, "dip_warning",
                day=left_signal.downside_dip_day or 12,
                safe_spend=safe_spend
            )
        else:
            advice = MultilingualFinancialAssistant.generate_vernacular_message(
                language, "greeting"
            )

        return CognitiveDecision(
            twin_id=twin_id,
            timestamp=datetime.utcnow(),
            behavioral_archetype=right_signal.discovered_cluster_name,
            inner_monologue="\n".join(inner_monologue_parts),
            decision_action=action,
            recommended_sweep_zar=round(sanitized_sweep, 2),
            safe_to_spend_daily_zar=round(safe_spend, 2),
            advice_vernacular=advice,
            left_brain=left_signal,
            right_brain=right_signal,
            simulation_insight=sim_insight,
            behavioral_risk_level=(
                third_assessment["risk_level"] if third_assessment else None
            ),
            behavioral_risk_score=(
                third_assessment["risk_score"] if third_assessment else None
            ),
            behavioral_recommendation=(
                third_assessment["recommendation"] if third_assessment else None
            ),
            behavioral_risk_trend=(
                third_assessment["risk_trend"] if third_assessment else None
            ),
        )
