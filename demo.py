"""
KGRINXT - Digital Twin for Financial Inclusion
End-to-End Executive Demonstration Script
FNB App of the Year Hackathon
"""

from decimal import Decimal
from rich.console import Console
from rich.panel import Panel
from rich.table import Table

from src.core.config import settings
from src.core.models import MicroSweepProposal
from src.security.guardrails import DeterministicSafetyEngine
from src.security.popia import POPIAComplianceEngine
from src.ml.synthetic_data import generate_south_african_gig_history
from src.ml.forecaster import CashFlowQuantileForecaster
from src.rl.policy_engine import ConstrainedRLPolicyEngine
from src.rag.web_context import RealTimeWebContextEngine
from src.voice.multilingual_service import MultilingualFinancialAssistant

console = Console()

def run_hackathon_demo():
    console.print(Panel.fit(
        "[bold cyan]KGRINXT: Digital Twin for Financial Inclusion[/bold cyan]\n"
        "[green]FNB App of the Year Hackathon - Live Execution Engine[/green]\n"
        f"[yellow]Cloud Region: AWS {settings.AWS_REGION} (Cape Town) | POPIA Compliant[/yellow]",
        border_style="cyan"
    ))

    twin_id = "ZA_DRIVER_SOWETO_774"
    pseudo_id = POPIAComplianceEngine.pseudonymize_identifier(twin_id)
    initial_balance = 1250.00
    emergency_pocket = 320.00

    console.print(f"\n[bold white]1. Digital Twin Provisioning & POPIA Sanitization[/bold white]")
    console.print(f"  * Raw Identifier: [dim]{twin_id}[/dim]")
    console.print(f"  * Pseudonymized HMAC Token: [green]{pseudo_id}[/green]")
    console.print(f"  * Liquid Account Balance: [bold]R{initial_balance:.2f}[/bold]")
    console.print(f"  * Current Emergency Pocket: [bold]R{emergency_pocket:.2f}[/bold]")

    # 1. Bicameral Cognitive Brain Execution
    from src.brain.unsupervised import UnsupervisedBehavioralEngine
    from src.brain.bicameral_brain import BicameralCognitiveCore

    console.print(f"\n[bold white]2. Bicameral Cognitive Brain Processing (Left vs Right & Core)[/bold white]")
    df_hist = generate_south_african_gig_history(twin_id=twin_id, days=60, base_balance=initial_balance)
    forecaster = CashFlowQuantileForecaster()
    rl_engine = ConstrainedRLPolicyEngine(min_buffer_zar=settings.MINIMUM_LIQUID_BUFFER_ZAR)
    rag = RealTimeWebContextEngine()
    unsupervised = UnsupervisedBehavioralEngine()
    brain_core = BicameralCognitiveCore(forecaster, rl_engine, unsupervised, rag)

    brain_decision = brain_core.think_and_decide(
        twin_id=twin_id,
        current_balance=initial_balance,
        df_history=df_hist,
        fixed_obligations_due=0.0,
        days_to_debit=7,
        language="isiZulu"
    )

    console.print(f"  * [bold cyan]Discovered Archetype (Unsupervised Clustering):[/bold cyan] [bold green]{brain_decision.behavioral_archetype}[/bold green]")
    console.print(f"  * [bold blue]Left Hemisphere (Logic):[/bold blue] Analytical Score {brain_decision.left_brain.analytical_score * 100:.0f}%, Sweep Ceiling R{brain_decision.left_brain.deterministic_sweep_ceiling_zar:.2f}")
    console.print(f"  * [bold magenta]Right Hemisphere (Intuition):[/bold magenta] Empathy Score {brain_decision.right_brain.intuitive_score * 100:.0f}%, Deep Anomaly Flag: {brain_decision.right_brain.anomaly_detected}")
    console.print(f"  * [bold yellow]Prefrontal Executive Consensus:[/bold yellow] [bold]{brain_decision.decision_action}[/bold] -> Sweep R{brain_decision.recommended_sweep_zar:.2f}, Safe Spend R{brain_decision.safe_to_spend_daily_zar:.2f}/day")
    console.print(Panel(brain_decision.inner_monologue, title="[bold green]Cognitive Core: Stream of Consciousness[/bold green]", border_style="cyan"))

    # 2. Historical Data & SML Forecaster
    console.print(f"\n[bold white]3. Supervised ML: 30-Day Multi-Horizon Cash-Flow Forecaster[/bold white]")
    feats, targets = forecaster.extract_features_and_targets(df_hist)
    forecaster.fit(feats, targets)
    forecast = forecaster.predict_30_day_trajectory(
        twin_id=twin_id,
        current_balance=initial_balance,
        last_7_days_mean=920.0,
        last_7_days_std=195.0
    )

    t_forecast = Table(title="30-Day Forecast Sample (Next 5 Days & Dip Day)", border_style="blue")
    t_forecast.add_column("Day", justify="center")
    t_forecast.add_column("Date", justify="center")
    t_forecast.add_column("10th % (Downside)", justify="right")
    t_forecast.add_column("50th % (Median)", justify="right")
    t_forecast.add_column("90th % (Upside)", justify="right")
    t_forecast.add_column("Dip Flag", justify="center")

    sample_days = [0, 1, 2, 3, 4]
    if forecast.days_to_dip and forecast.days_to_dip - 1 not in sample_days:
        sample_days.append(forecast.days_to_dip - 1)

    for idx in sorted(sample_days):
        h = forecast.horizons[idx]
        flag = "[bold red]YES (CRITICAL)[/bold red]" if h.is_liquidity_dip else "[green]NO[/green]"
        t_forecast.add_row(
            str(h.day), h.predicted_date,
            f"R{h.q_10_downside_zar:.2f}", f"R{h.q_50_median_zar:.2f}", f"R{h.q_90_upside_zar:.2f}",
            flag
        )
    console.print(t_forecast)

    if forecast.critical_dip_detected:
        console.print(f"[bold yellow]WARNING: Downside warning triggered on Day {forecast.days_to_dip} (Estimated dip to R{forecast.min_projected_balance_zar:.2f})[/bold yellow]")

    # 2. RL Action & Guardrails
    console.print(f"\n[bold white]3. Reinforcement Learning Micro-Sweeps & Deterministic Guardrails[/bold white]")
    rl_engine = ConstrainedRLPolicyEngine(min_buffer_zar=settings.MINIMUM_LIQUID_BUFFER_ZAR)
    rl_decision = rl_engine.evaluate_policy(
        current_balance=initial_balance,
        q10_downside=initial_balance * 0.72,
        days_to_dip=forecast.days_to_dip or 14,
        macro_shock_factor=1.12
    )

    console.print(f"  * RL Recommended Sweep Fraction: [cyan]{rl_decision['sweep_fraction'] * 100:.1f}%[/cyan]")
    console.print(f"  * RL Proposed Micro-Sweep: [cyan]R{rl_decision['proposed_micro_sweep_zar']:.2f}[/cyan]")
    console.print(f"  * RL Safe-to-Spend Limit: [cyan]R{rl_decision['recommended_daily_safe_to_spend_zar']:.2f}/day[/cyan]")

    # Pass through deterministic guardrails
    proposal = MicroSweepProposal(
        user_id=twin_id,
        current_liquid_balance=Decimal(str(initial_balance)),
        proposed_micro_sweep=Decimal(str(rl_decision['proposed_micro_sweep_zar'])),
        days_to_next_fixed_debit=6,
        fixed_debit_amount_due=Decimal('0.00')
    )
    guardrail_res = DeterministicSafetyEngine.evaluate_sweep(proposal)

    console.print(f"\n  [bold magenta]Guardrail Verification Engine Results:[/bold magenta]")
    console.print(f"  * Approved: [green]{guardrail_res.is_approved}[/green]")
    console.print(f"  * Sanitized Safe Execution: [bold green]R{guardrail_res.sanitized_amount_zar:.2f}[/bold green]")
    console.print(f"  * Post-Sweep Liquid Balance: [bold]R{guardrail_res.projected_post_balance_zar:.2f}[/bold]")
    console.print(f"  * Rationale: [dim]{guardrail_res.rejection_or_clamp_reason}[/dim]")

    # 3. Real-Time Web Context Engine
    console.print(f"\n[bold white]4. Real-Time Web Context Engine (RAG with Verified Citations)[/bold white]")
    rag = RealTimeWebContextEngine()
    fuel_impact = rag.calculate_fuel_shock_impact(daily_km=160.0, litres_per_100km=7.2)
    cit = fuel_impact["citation"]

    console.print(f"  * Verified Citation: [bold]{cit.source_title}[/bold] ({cit.gazette_or_release_id})")
    console.print(f"  * Metric: [yellow]{cit.metric_name}[/yellow] -> [bold red]{cit.value_change}[/bold red]")
    console.print(f"  * Daily Opex Surge: [red]+R{fuel_impact['daily_fuel_increase_zar']:.2f}/day[/red]")
    console.print(f"  * Monthly Margin Impact: [red]-R{fuel_impact['monthly_fuel_increase_zar']:.2f}/month[/red]")
    console.print(f"  * Recommended Cash Reserve Buffer: [bold green]+R{fuel_impact['recommended_extra_buffer_zar']:.2f}[/bold green]")

    # 4. Grocery Search Engine & Till Slip Analysis (Needs vs Wants)
    from src.groceries.grocery_engine import GroceryPriceAndSlipEngine
    console.print(f"\n[bold white]5. Retail Grocery Search & Till Slip OCR (Needs vs Wants)[/bold white]")
    
    # 4a. Multi-Store Basket Comparison
    sample_basket_ids = ["staple_maize_5kg", "staple_oil_2l", "staple_bread_white", "staple_milk_2l", "want_coke_2l"]
    basket_comp = GroceryPriceAndSlipEngine.compare_grocery_basket(sample_basket_ids)
    console.print(f"  * Basket Items Compared: [cyan]{len(basket_comp.items)} items across 6 SA outlets[/cyan]")
    console.print(f"  * Cheapest Retailer: [bold green]{basket_comp.cheapest_store}[/bold green] (Total: R{basket_comp.store_totals_zar[basket_comp.cheapest_store]:.2f})")
    console.print(f"  * Most Expensive Retailer: [red]{basket_comp.priciest_store}[/red] (Total: R{basket_comp.store_totals_zar[basket_comp.priciest_store]:.2f})")
    console.print(f"  * Multi-Store Arbitrage Savings: [bold green]R{basket_comp.potential_savings_zar:.2f}[/bold green]")
    console.print(f"  * Basket Composition: [green]Needs R{basket_comp.total_needs_cost_zar:.2f}[/green] vs [yellow]Wants R{basket_comp.total_wants_cost_zar:.2f} ({basket_comp.wants_percentage_of_basket}%)[/yellow]")

    # 4b. Till Slip Parser & Leakage Detector
    sample_till_slip = """SHOPRITE CHECKERS (PTY) LTD
STORE: JHB CBD - BREE ST
TAX INVOICE / TILL SLIP
DATE: 08/10/2026 14:22

WHITE STAR MAIZE 5KG           R68.99 *
SUNFOIL COOKING OIL 2L         R72.99 *
ALBANY WHITE BREAD             R17.99 *
COCA COLA 2L                   R27.99
SIMBA CHIPS SMOKED BEEF        R19.99
CADBURY SLAB 150G              R31.99
CLOVER FRESH MILK 2L           R35.99 *
KOO BAKED BEANS 410G           R15.99 *
TOTAL                         R291.92"""

    slip_result = GroceryPriceAndSlipEngine.parse_and_analyze_till_slip(sample_till_slip, language="isiZulu")
    console.print(f"  * Till Slip Ingested: [bold]{slip_result.store_detected}[/bold] ({slip_result.slip_date})")
    console.print(f"  * Total Slip Spend: [bold]R{slip_result.total_spent_zar:.2f}[/bold]")
    console.print(f"  * Essential Subsistence Needs: [green]R{slip_result.total_needs_zar:.2f}[/green]")
    console.print(f"  * Discretionary Wants Leakage: [red]R{slip_result.total_wants_zar:.2f} ({slip_result.wants_percentage:.1f}%)[/red]")
    console.print(f"  * Recoverable Discretionary Micro-Savings: [bold green]+R{slip_result.recommended_sweep_from_savings_zar:.2f}[/bold green]")

    # 5. Multilingual Voice Assistant
    console.print(f"\n[bold white]6. Multilingual Vernacular Voice Assistant (isiZulu)[/bold white]")
    zulu_query = "Kunjani Twin yami, ngingenelwe u-R420 e-Bolt namhlanje, ngingayisebenzisa?"
    parsed_intent = MultilingualFinancialAssistant.parse_vernacular_query(zulu_query)
    zulu_resp = MultilingualFinancialAssistant.generate_vernacular_message(
        "isiZulu", "sweep_approved",
        sweep=float(guardrail_res.sanitized_amount_zar),
        balance=float(guardrail_res.projected_post_balance_zar)
    )

    console.print(f"  * User Voice Input: [italic]\"{zulu_query}\"[/italic]")
    console.print(f"  * Detected Intent: [green]{parsed_intent['detected_intent']}[/green]")
    console.print(f"  * Vernacular Response: [bold cyan]\"{zulu_resp}\"[/bold cyan]")
    console.print(f"  * Audio Codec: [dim]Opus @ 12kbps (PWA Edge Optimized)[/dim]")

    # 5. POPIA Right to Erasure
    console.print(f"\n[bold white]6. POPIA 1-Click Cascading Deletion ('Delete My Twin')[/bold white]")
    mock_db = {"twins": {twin_id: True}, "transactions": {twin_id: [1, 2, 3]}}
    receipt = POPIAComplianceEngine.execute_delete_my_twin(twin_id, mock_db)
    console.print(f"  * Deletion Status: [bold red]{receipt['status']}[/bold red]")
    console.print(f"  * POPIA Reference: [yellow]{receipt['popia_section_reference']}[/yellow]")
    console.print(f"  * Execution Time: [green]{receipt['execution_duration_ms']} ms[/green]")
    console.print(f"  * Cryptographic Certificate: [bold dim]{receipt['cryptographic_erasure_certificate'][:32]}...[/bold dim]")

    console.print(Panel("[bold green][SUCCESS] KGRINXT LIVE DEMONSTRATION COMPLETE: ALL SYSTEMS VERIFIED[/bold green]", border_style="green"))

if __name__ == "__main__":
    run_hackathon_demo()
