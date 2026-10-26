# -*- coding: utf-8 -*-
"""
KGRINXT - Institutional Financial Digital Twin Platform.

Enterprise Banking & Fiduciary Client Architecture:
- 24-Hour Behavioral & Psychometric Diagnostics (Spending volatility, stress indices, macro environment)
- Multi-Perspective Workspace (Retail Client vs. Institutional Bank & CFP Advisor View)
- Plotly Financial Visualizations (Cash Flow Waterfall, Asset Allocation Sankey, Quantile Cash Dips)
- Zero-Trust Guardrails, Step-Up 2FA Challenge Modals, Balance Privacy Masking
- Full Fiduciary Statutory Suite: Two-Pot, s11F, s12T, NCA Reg 23A, Matrimonial Accrual & Wills
"""

import streamlit as st
import sys
import uuid
from datetime import datetime
from decimal import Decimal
from pathlib import Path
from streamlit.errors import StreamlitSecretNotFoundError

import pandas as pd
import plotly.graph_objects as go

PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from src.brain.memory_store import EpisodicMemoryStore
from src.brain.bicameral_brain import BicameralCognitiveCore
from src.brain.naive_engine import naive_engine
from src.brain.unsupervised import UnsupervisedBehavioralEngine
from src.core.config import get_admin_credentials, settings
from src.core.models import MicroSweepProposal
from src.document.export_engine import export_to_pdf
from src.document.ingestion_engine import DocumentIngestionEngine
from src.document.persistence import list_documents
from src.groceries.grocery_engine import GroceryPriceAndSlipEngine
from src.ml.forecaster import CashFlowQuantileForecaster
from src.ml.synthetic_data import generate_south_african_gig_history
from src.planner.estate_planner import EstatePlanner
from src.rag.web_context import RealTimeWebContextEngine
from src.rl.policy_engine import ConstrainedRLPolicyEngine
from src.security.guardrails import DeterministicSafetyEngine
from src.security.popia import POPIAComplianceEngine
from src.voice.multilingual_service import MultilingualFinancialAssistant
from src.wealth.matrimonial_engine import SouthAfricanMatrimonialEngine
from src.wealth.sars_statutory import SARSStatutoryCalculator

# ---------------------------------------------------------------------------
# 1. Page Configuration & Design System Tokens
# ---------------------------------------------------------------------------
st.set_page_config(
    page_title="KGRINXT | Enterprise Financial Digital Twin",
    page_icon="🇿🇦",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom Institutional CSS
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&family=JetBrains+Mono:wght@400;600&display=swap');
    
    :root {
        --bg-main: #0b0f19;
        --card-bg: rgba(17, 24, 39, 0.75);
        --border-glass: rgba(255, 255, 255, 0.08);
        --accent-emerald: #10b981;
        --accent-rose: #f43f5e;
        --accent-cyan: #06b6d4;
        --accent-amber: #f59e0b;
    }
    
    .stApp {
        background-color: var(--bg-main);
        font-family: 'Inter', sans-serif;
    }
    
    .fin-metric-card {
        background: var(--card-bg);
        border: 1px solid var(--border-glass);
        border-radius: 12px;
        padding: 16px 20px;
        box-shadow: 0 4px 20px rgba(0, 0, 0, 0.4);
        margin-bottom: 12px;
    }
    
    .fin-mono {
        font-family: 'JetBrains Mono', monospace;
        font-weight: 600;
        letter-spacing: -0.02em;
    }
    
    .badge-popia {
        background-color: rgba(16, 185, 129, 0.15);
        color: #34d399;
        border: 1px solid rgba(16, 185, 129, 0.3);
        padding: 3px 10px;
        border-radius: 12px;
        font-size: 0.8rem;
        font-weight: 600;
    }
    
    .badge-fiduciary {
        background-color: rgba(6, 182, 212, 0.15);
        color: #38bdf8;
        border: 1px solid rgba(6, 182, 212, 0.3);
        padding: 3px 10px;
        border-radius: 12px;
        font-size: 0.8rem;
        font-weight: 600;
    }
</style>
""", unsafe_allow_html=True)

# ---------------------------------------------------------------------------
# 2. Session Initialization & Digital Twin Persistence
# ---------------------------------------------------------------------------
from src.voice.i18n import get_translation

# --- AUTHENTICATION LAYER ---
if "authenticated" not in st.session_state:
    st.session_state.authenticated = False

if not st.session_state.authenticated:
    try:
        cloud_secrets = st.secrets
        admin_user, admin_pass = get_admin_credentials(cloud_secrets)
    except StreamlitSecretNotFoundError:
        admin_user, admin_pass = get_admin_credentials()

    if not admin_user or not admin_pass:
        st.error("Administrator sign-in is not configured.")
        st.info(
            "Set ADMIN_USER and ADMIN_PASS in your local .env file or in "
            "Streamlit Cloud app settings under Secrets."
        )
        st.stop()

    # Institutional Login UI
    st.markdown("""
        <div style='text-align: center; padding: 2rem 0;'>
            <h1 style='color: #06b6d4; font-family: "Inter", sans-serif;'>KGRINXT</h1>
            <p style='color: #9ca3af;'>Enterprise Financial Digital Twin Access</p>
        </div>
    """, unsafe_allow_html=True)

    with st.container():
        col1, col2, col3 = st.columns([1, 2, 1])
        with col2:
            with st.form("login_form"):
                st.subheader("Secure Login")
                username = st.text_input("Username")
                password = st.text_input("Password", type="password")
                submit = st.form_submit_button("Authorize Access", width="stretch")

                if submit:
                    if username == admin_user and password == admin_pass:
                        st.session_state.authenticated = True
                        st.rerun()
                    else:
                        st.error("Invalid credentials. Please contact your Fiduciary Administrator.")

    st.stop() # Block the rest of the app until authenticated
# --- END AUTHENTICATION LAYER ---

memory_store = EpisodicMemoryStore()


def initialize_twin_state(twin_id: str) -> None:
    """Start an isolated demo twin with safe, predictable defaults."""
    memory = memory_store.load_memory(twin_id)
    profile = memory.get("profile", {})
    st.session_state.twin_id = twin_id
    st.session_state.liquid_balance = 1250.00
    st.session_state.emergency_pocket = 380.00
    st.session_state.safe_to_spend = 135.00
    st.session_state.debt = 45000.00
    st.session_state.assets = 120000.00
    st.session_state.investments = 25000.00
    st.session_state.marital_regime = "ANC_WITH_ACCRUAL"
    st.session_state.spouse_wealth = 65000.00
    st.session_state.preferred_name = profile.get("preferred_name", "Driver Sipho")
    st.session_state.lang = profile.get("preferred_language", "English")
    st.session_state.mask_balances = False
    st.session_state.user_role = "Retail Client"
    st.session_state.simple_mode = True
    st.session_state.df_history = generate_south_african_gig_history(
        twin_id=twin_id, days=60, base_balance=st.session_state.liquid_balance
    )
    naive_engine.update(
        twin_id,
        {
            "liquid_balance_zar": st.session_state.liquid_balance,
            "emergency_pocket_zar": st.session_state.emergency_pocket,
        },
    )


# ---------------------------------------------------------------
# 2a. Document Ingestion UI (CSV, PDF, Image) and button
# ---------------------------------------------------------------
st.sidebar.subheader("📥 Document Ingestion")
uploaded_file = st.sidebar.file_uploader(
    "Upload a CSV, PDF or Image",
    type=["csv", "pdf", "png", "jpg", "jpeg"],
    key="doc_uploader",
)

def ingest_document():
    if uploaded_file is None:
        st.toast("Please select a file first.", icon="⚠️")
        return
    engine = DocumentIngestionEngine()
    try:
        fname = uploaded_file.name.lower()
        if fname.endswith(".csv"):
            data = engine.parse_to_standard_format(pd.read_csv(uploaded_file))
        elif fname.endswith(".pdf"):
            data = engine.parse_to_standard_format(
                engine.ingest_pdf(uploaded_file.getvalue())
            )
        else:
            data = engine.parse_to_standard_format(
                engine.ingest_image(uploaded_file.getvalue())
            )
    except (
        OSError,
        RuntimeError,
        UnicodeDecodeError,
        ValueError,
        pd.errors.EmptyDataError,
        pd.errors.ParserError,
    ) as exc:
        st.error(f"Could not process {uploaded_file.name}: {exc}")
        return

    if data:
        st.session_state.ingested_records = data
        st.success(f"Ingested {len(data)} records from {uploaded_file.name}")
        st.table(data)
    else:
        st.warning("No transactions could be extracted from this file.")

if st.sidebar.button("Ingest Document", key="ingest_btn"):
    ingest_document()

if "twin_id" not in st.session_state:
    initialize_twin_state(f"ZA_TWIN_{uuid.uuid4().hex[:10].upper()}")

# Helper function for masked values
def format_zar(amount: float) -> str:
    if st.session_state.get("mask_balances", False):
        return "R ••••••"
    return f"R{amount:,.2f}"

# ---------------------------------------------------------------------------
# 3. Sidebar: Fiduciary Navigation, Twin Controls & POPIA
# ---------------------------------------------------------------------------
st.sidebar.title("KGRINXT Platform")
st.sidebar.markdown(f"<span class='badge-popia'>POPIA: AWS {settings.AWS_REGION} (Cape Town)</span>", unsafe_allow_html=True)
st.sidebar.caption(f"**Twin ID:** `{st.session_state.twin_id}`")
st.sidebar.caption(f"**HMAC Token:** `{POPIAComplianceEngine.pseudonymize_identifier(st.session_state.twin_id)}`")

st.sidebar.divider()
st.sidebar.subheader("Security & Interface Controls")

# Initialize selected_lang and selected_lang_code early to avoid NameError
selected_lang = st.session_state.get("lang", "English")
lang_map = {"English": "en", "Afrikaans": "af", "Sesotho": "st", "isiZulu": "zu"}
selected_lang_code = lang_map.get(selected_lang, "en")

# Role Switcher: Bank/Advisor vs. Retail Client
st.session_state.user_role = st.sidebar.selectbox(
    get_translation("active_perspective", selected_lang_code),
    [
        get_translation("role_retail", selected_lang_code),
        get_translation("role_institutional", selected_lang_code),
    ],
    index=0 if st.session_state.simple_mode else 1
)
st.session_state.simple_mode = (
    st.session_state.user_role == get_translation("role_retail", selected_lang_code)
)

# Sensitive Balance Masking Toggle
st.session_state.mask_balances = st.sidebar.toggle(
    get_translation("privacy_mode", selected_lang_code),
    value=st.session_state.mask_balances
)

# Language Selector
lang_options = list(MultilingualFinancialAssistant.ui_text_map.keys())
selected_lang = st.sidebar.selectbox(
    get_translation("preferred_language", selected_lang_code),
    options=lang_options,
    index=lang_options.index(st.session_state.get("lang", "English"))
)
selected_lang_code = lang_map.get(selected_lang, "en")
st.session_state.lang = selected_lang
assistant = MultilingualFinancialAssistant(language=selected_lang)

st.sidebar.divider()
st.sidebar.subheader("Digital Twin Lifecycle")
if st.sidebar.button("Provision Fresh Twin", width="stretch"):
    initialize_twin_state(f"ZA_TWIN_{uuid.uuid4().hex[:10].upper()}")
    st.session_state.deletion_receipt = None
    st.rerun()

confirm_delete = st.sidebar.checkbox(
    "I understand this permanently deletes this twin",
    key=f"confirm_delete_{st.session_state.twin_id}",
)
if st.sidebar.button(
    "POPIA: Permanently Delete My Twin",
    type="secondary",
    width="stretch",
    disabled=not confirm_delete,
):
    deleted_twin_id = st.session_state.twin_id
    deleted = memory_store.delete_memory(deleted_twin_id)
    deletion_store = {"twins": {deleted_twin_id: True} if deleted else {}}
    receipt = POPIAComplianceEngine.execute_delete_my_twin(
        deleted_twin_id, deletion_store
    )
    st.session_state.deletion_receipt = receipt
    st.session_state.pop("ingested_records", None)
    initialize_twin_state(f"ZA_TWIN_{uuid.uuid4().hex[:10].upper()}")
    st.rerun()

if st.session_state.get("deletion_receipt"):
    st.sidebar.success("The previous twin record was deleted.")
    st.sidebar.json(st.session_state.deletion_receipt)

# ---------------------------------------------------------------------------
# 4. Header: Time-Aware Fiduciary Greeting & High-Level KPIs
# ---------------------------------------------------------------------------
greeting_info = memory_store.get_time_aware_greeting(
    st.session_state.get("preferred_name", "Driver Sipho"),
    language=selected_lang
)
if isinstance(greeting_info, dict):
    st.title(greeting_info.get("salutation", "Welcome"))
    st.caption(greeting_info.get("prompt", ""))
else:
    st.title(greeting_info)

# Top KPI Metric Row
kpi1, kpi2, kpi3, kpi4 = st.columns(4)
with kpi1:
    st.metric("Liquid Cash Balance", format_zar(st.session_state.liquid_balance), "+R240 (Fares)")
with kpi2:
    st.metric("Emergency Buffer Pocket", format_zar(st.session_state.emergency_pocket), "Autonomous Yield")
with kpi3:
    st.metric("Daily Safe-to-Spend", f"{format_zar(st.session_state.safe_to_spend)}/day", "RL Constraint")
with kpi4:
    st.metric("Zero-Trust Invariant Floor", f"R{settings.MINIMUM_LIQUID_BUFFER_ZAR:.2f}", "Protected")

st.divider()

# ---------------------------------------------------------------------------
# 5. Enterprise Consolidated Workspaces (4 Focused Modules)
# ---------------------------------------------------------------------------
main_tabs = st.tabs([
    "Liquidity Cockpit & Daily Execution",
    "Cognitive Twin & 24h Diagnostics",
    "Statutory Wealth & Asset Protection",
    "Zero-Trust Guardrails & Fiduciary Vault"
])

# ===========================================================================
# MODULE 1: LIQUIDITY COCKPIT & DAILY EXECUTION
# ===========================================================================
with main_tabs[0]:
    if st.session_state.simple_mode:
        st.header(get_translation("tab_liquidity", selected_lang_code))
        st.caption("Check how much money you have and what is safe to spend today.")
    else:
        st.header("Liquidity Cockpit & Real-Time Cash Flow Rails")
        st.caption("24-Hour dynamic balance decomposition, probabilistic downside protection, and automated micro-sweeps.")

    if st.session_state.simple_mode:
        # Simplified View: High Contrast Indicators
        safe_spend = st.session_state.safe_to_spend
        col_s1, col_s2 = st.columns(2)
        with col_s1:
            st.metric("💰 Safe to Spend Today", format_zar(safe_spend))
        with col_s2:
            status_color = "green" if safe_spend > 100 else "yellow" if safe_spend > 0 else "red"
            st.markdown(f"<div style='padding:10px; border-radius:10px; background-color:{status_color}; color:white; font-weight:bold; text-align:center;'>{'✅ Safe' if status_color == 'green' else '⚠️ Tight' if status_color == 'yellow' else '❌ Critical'}</div>", unsafe_allow_html=True)

        with st.expander("🔍 Show me the math (Detailed Charts)"):
            st.info("These charts show exactly how your money is moving. Green is money coming in, red is money going out.")
            # [The original Plotly charts go here - moved into expander]
            col_chart1, col_chart2 = st.columns([1, 1])
            with col_chart1:
                st.subheader("Money Flow")
                opening = st.session_state.liquid_balance
                inflow = 420.00
                needs = 180.00
                fuel = 75.00
                fixed_debit = 350.00
                sweep = 42.00
                ending = opening + inflow - needs - fuel - fixed_debit - sweep
                fig_waterfall = go.Figure(go.Waterfall(
                    name="Daily Cash Flow", orientation="v",
                    measure=["absolute", "relative", "relative", "relative", "relative", "relative", "total"],
                    x=["Opening", "Income", "Needs", "Fuel", "Bill", "Saving", "End"],
                    text=[f"R{v:,.0f}" for v in [opening, inflow, -needs, -fuel, -fixed_debit, -sweep, ending]],
                    y=[opening, inflow, -needs, -fuel, -fixed_debit, -sweep, ending],
                    decreasing={"marker": {"color": "#f43f5e"}},
                    increasing={"marker": {"color": "#10b981"}},
                    totals={"marker": {"color": "#06b6d4"}},
                    connector={"line": {"color": "rgba(255,255,255,0.2)"}}
                ))
                fig_waterfall.update_layout(template="plotly_dark", paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)", height=300, margin=dict(l=20, r=20, t=30, b=20), yaxis=dict(tickprefix="R"))
                st.plotly_chart(fig_waterfall, width="stretch")

            with col_chart2:
                st.subheader("Where your money goes")
                fig_sankey = go.Figure(data=[go.Sankey(
                    node=dict(pad=18, thickness=16, line=dict(color="#111827", width=0.5),
                        label=["Earnings", "Tax", "Net", "Needs", "Wants", "Debt", "Pocket", "Pool"],
                        color=["#06b6d4", "#f43f5e", "#10b981", "#fbbf24", "#f43f5e", "#ef4444", "#34d399", "#818cf8"]),
                    link=dict(source=[0, 0, 2, 2, 2, 2, 2], target=[1, 2, 3, 4, 5, 6, 7], value=[850.0, 7650.0, 3200.0, 1100.0, 1850.0, 950.0, 550.0], color="rgba(255, 255, 255, 0.15)")
                )])
                fig_sankey.update_layout(template="plotly_dark", paper_bgcolor="rgba(0,0,0,0)", height=300, margin=dict(l=20, r=20, t=30, b=20))
                st.plotly_chart(fig_sankey, width="stretch")
    else:
        # Institutional View
        st.header("Liquidity Cockpit & Real-Time Cash Flow Rails")
        st.caption("24-Hour dynamic balance decomposition, probabilistic downside protection, and automated micro-sweeps.")
        col_chart1, col_chart2 = st.columns([1, 1])
        with col_chart1:
            st.subheader("Liquidity Trajectory Decomposition")
            opening = st.session_state.liquid_balance
            inflow = 420.00
            needs = 180.00
            fuel = 75.00
            fixed_debit = 350.00
            sweep = 42.00
            ending = opening + inflow - needs - fuel - fixed_debit - sweep
            fig_waterfall = go.Figure(go.Waterfall(
                name="Daily Cash Flow", orientation="v",
                measure=["absolute", "relative", "relative", "relative", "relative", "relative", "total"],
                x=["Opening Balance", "Gig Inflow", "Living Needs", "Fuel Shock", "Debit Order", "Micro-Sweep", "Projected Safe"],
                text=[f"R{v:,.0f}" for v in [opening, inflow, -needs, -fuel, -fixed_debit, -sweep, ending]],
                y=[opening, inflow, -needs, -fuel, -fixed_debit, -sweep, ending],
                decreasing={"marker": {"color": "#f43f5e"}},
                increasing={"marker": {"color": "#10b981"}},
                totals={"marker": {"color": "#06b6d4"}},
                connector={"line": {"color": "rgba(255,255,255,0.2)"}}
            ))
            fig_waterfall.add_hline(y=settings.MINIMUM_LIQUID_BUFFER_ZAR, line_dash="dash", line_color="#f59e0b", annotation_text=f"Mandatory Buffer (R{settings.MINIMUM_LIQUID_BUFFER_ZAR})", annotation_position="bottom right")
            fig_waterfall.update_layout(template="plotly_dark", paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)", height=340, margin=dict(l=20, r=20, t=30, b=20), yaxis=dict(tickprefix="R"))
            st.plotly_chart(fig_waterfall, width="stretch")
        with col_chart2:
            st.subheader("Income Allocation Rails")
            fig_sankey = go.Figure(data=[go.Sankey(
                node=dict(pad=18, thickness=16, line=dict(color="#111827", width=0.5),
                    label=["Gross Gig Earnings", "Statutory SARS/PAYE", "Net Inflow", "Subsistence Needs", "Discretionary Wants", "Debt Installment", "Emergency Pocket", "Stokvel Pool"],
                    color=["#06b6d4", "#f43f5e", "#10b981", "#fbbf24", "#f43f5e", "#ef4444", "#34d399", "#818cf8"]),
                link=dict(source=[0, 0, 2, 2, 2, 2, 2], target=[1, 2, 3, 4, 5, 6, 7], value=[850.0, 7650.0, 3200.0, 1100.0, 1850.0, 950.0, 550.0], color="rgba(255, 255, 255, 0.15)")
            )])
            fig_sankey.update_layout(template="plotly_dark", paper_bgcolor="rgba(0,0,0,0)", height=340, margin=dict(l=20, r=20, t=30, b=20))
            st.plotly_chart(fig_sankey, width="stretch")

    st.divider()

    # 30-Day Cash Dip Quantile Forecaster
    if st.session_state.simple_mode:
        st.subheader(get_translation("tab_liquidity", selected_lang_code) + " Forecast")
        st.caption("We look at your past 60 days to guess if you might run low on cash soon.")
    else:
        st.subheader("Probabilistic 30-Day Quantile Trajectory (Cash Dip Detection)")

    forecaster = CashFlowQuantileForecaster()
    forecast_res = forecaster.predict_30_day_trajectory(
        twin_id=st.session_state.twin_id,
        current_balance=st.session_state.liquid_balance,
        last_7_days_mean=980.0,
        last_7_days_std=230.0
    )
    df_plot = pd.DataFrame([h.model_dump() for h in forecast_res.horizons])

    fig_fan = go.Figure()
    fig_fan.add_trace(go.Scatter(x=df_plot["predicted_date"], y=df_plot["q_90_upside_zar"], name="Upside", line=dict(color="rgba(16, 185, 129, 0.3)")))
    fig_fan.add_trace(go.Scatter(x=df_plot["predicted_date"], y=df_plot["q_50_median_zar"], name="Expected", line=dict(color="#06b6d4", width=2)))
    fig_fan.add_trace(go.Scatter(x=df_plot["predicted_date"], y=df_plot["q_10_downside_zar"], name="Downside", line=dict(color="#f43f5e", width=2), fill="tonexty", fillcolor="rgba(244, 63, 94, 0.1)"))
    fig_fan.add_hline(y=settings.MINIMUM_LIQUID_BUFFER_ZAR, line_dash="dash", line_color="#f59e0b", annotation_text="Safety Floor")
    fig_fan.update_layout(template="plotly_dark", paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)", height=280, margin=dict(l=20, r=20, t=20, b=20), yaxis=dict(tickprefix="R"))
    st.plotly_chart(fig_fan, width="stretch")

    if forecast_res.critical_dip_detected:
        if st.session_state.simple_mode:
            st.warning(f"⚠️ Heads up: It looks like you might run low on cash around Day {forecast_res.days_to_dip}. We've automatically slowed down your savings to keep you safe.")
        else:
            st.warning(f"Cash Cliff Detected: Downside projection dips to R{forecast_res.min_projected_balance_zar:.2f} on Day {forecast_res.days_to_dip}. Micro-sweeps are automatically throttled.")

    # Retail Grocery Price Arbitrage & Till Slip OCR
    st.divider()
    st.subheader("Retail Grocery Arbitrage & Expense Leakage OCR")
    c_g1, c_g2 = st.columns([1, 1])
    with c_g1:
        if st.button("Run Multi-Store Basket Comparison (Shoprite, USave, Boxer, Pick n Pay)", width="stretch"):
            basket_comp = GroceryPriceAndSlipEngine.compare_grocery_basket(["staple_maize_5kg", "staple_oil_2l", "staple_bread_white", "staple_milk_2l", "want_coke_2l"])
            st.success(f"Cheapest Store: **{basket_comp.cheapest_store}** | Multi-Store Arbitrage Savings: **R{basket_comp.potential_savings_zar:.2f}**")
            st.dataframe(
                pd.DataFrame(
                    list(basket_comp.store_totals_zar.items()),
                    columns=["Store", "Basket Total (ZAR)"],
                ),
                width="stretch",
            )

    with c_g2:
        default_slip = """SHOPRITE CHECKERS BREE ST
WHITE STAR MAIZE 5KG           R68.99 *
SUNFOIL COOKING OIL 2L         R72.99 *
ALBANY WHITE BREAD             R17.99 *
COCA COLA 2L                   R27.99
SIMBA CHIPS SMOKED BEEF        R19.99
TOTAL                         R207.95"""
        slip_in = st.text_area("Till Slip OCR Input", value=default_slip, height=120)
        if st.button("Parse Till Slip & Extract Leakage", width="stretch"):
            parsed_slip = GroceryPriceAndSlipEngine.parse_and_analyze_till_slip(slip_in, language=selected_lang)
            st.info(f"Needs: R{parsed_slip.total_needs_zar:.2f} | Wants Leakage: R{parsed_slip.total_wants_zar:.2f} ({parsed_slip.wants_percentage:.1f}%) | Advice: {parsed_slip.actionable_advice_vernacular}")

# ===========================================================================
# MODULE 2: COGNITIVE TWIN & 24H DIAGNOSTICS
# ===========================================================================
with main_tabs[1]:
    if st.session_state.simple_mode:
        st.header(get_translation("tab_cognitive", selected_lang_code))
        st.caption("Your digital twin is watching over your money. It notices patterns and warns you before problems happen.")
    else:
        st.header("Cognitive Twin & 24-Hour Behavioral Intelligence")
        st.caption("Deep psychometric diagnostics tracking client state-of-mind, spending habits, and macroeconomic environment shocks.")

    # The naïve model is the shared bridge across the three brain signals.
    bridge_snapshot = naive_engine.get(st.session_state.twin_id)
    latest_assessment = bridge_snapshot.get("behavioral_assessment", {})
    bridge_state = bridge_snapshot.get("brain_bridge", {})
    diag1, diag2, diag3, diag4 = st.columns(4)
    with diag1:
        st.metric(
            "KNN Decision Risk",
            latest_assessment.get("risk_level", "Awaiting check-in").title(),
            latest_assessment.get("risk_trend", "third brain"),
        )
    with diag2:
        score = latest_assessment.get("risk_score")
        st.metric("Third-Brain Risk Score", f"{score:.0%}" if score is not None else "—")
    with diag3:
        st.metric(
            "Combined Brain Risk",
            f"{bridge_state.get('combined_risk_score', 0.0):.0%}",
            "Naïve bridge",
        )
    with diag4:
        st.metric(
            "Naïve Balance Snapshot",
            format_zar(float(bridge_snapshot.get("liquid_balance_zar") or 0.0)),
            "Left-brain input",
        )

    st.divider()

    # Bicameral Cognitive Execution
    if st.session_state.simple_mode:
        st.subheader("What is my Twin thinking?")
    else:
        st.subheader("Bicameral Decision Synthesis: Left Logic vs. Right Intuition")

    forecaster = CashFlowQuantileForecaster()
    rl_policy = ConstrainedRLPolicyEngine(min_buffer_zar=settings.MINIMUM_LIQUID_BUFFER_ZAR)
    rag_engine = RealTimeWebContextEngine()
    unsupervised_engine = UnsupervisedBehavioralEngine()
    brain_core = BicameralCognitiveCore(
        forecaster, rl_policy, unsupervised_engine, rag_engine
    )
    now = datetime.now()
    day_options = [
        "Monday",
        "Tuesday",
        "Wednesday",
        "Thursday",
        "Friday",
        "Saturday",
        "Sunday",
    ]
    st.caption(
        "The KNN third brain is a decision-support prototype, not a medical assessment. "
        "Raw check-in answers are not stored in the twin's persistent memory."
    )
    with st.form("wellness_checkin"):
        wellness_col1, wellness_col2, wellness_col3 = st.columns(3)
        with wellness_col1:
            sleep_hours = st.number_input(
                "Sleep (hours)", min_value=0.0, max_value=24.0, value=7.0, step=0.5
            )
            energy = st.slider("Energy (0-10)", min_value=0, max_value=10, value=6)
        with wellness_col2:
            stress = st.slider("Stress (0-10)", min_value=0, max_value=10, value=4)
            mood = st.selectbox(
                "Mood",
                ["Very low", "Low", "Neutral", "Good", "Very good"],
                index=2,
            )
        with wellness_col3:
            hour = st.slider(
                "Time (hour)", min_value=0, max_value=23, value=now.hour
            )
            day = st.selectbox(
                "Day",
                day_options,
                index=now.weekday(),
            )
        update_thoughts = st.form_submit_button(
            "Assess wellbeing and update financial advice",
            type="primary",
            width="stretch",
        )

    if update_thoughts:
        wellness_data = {
            "sleep_hours": sleep_hours,
            "energy": energy,
            "stress": stress,
            "mood": mood,
            "hour": hour,
            "day": day,
        }
        brain_decision = brain_core.think_and_decide(
            twin_id=st.session_state.twin_id,
            current_balance=st.session_state.liquid_balance,
            df_history=st.session_state.df_history,
            fixed_obligations_due=350.0,
            days_to_debit=5,
            language=selected_lang,
            wellness_data=wellness_data,
        )
        st.info(
            f"**KNN third brain — {brain_decision.behavioral_risk_level.title()} "
            f"decision pressure ({brain_decision.behavioral_risk_score:.0%}, "
            f"{brain_decision.behavioral_risk_trend}):** "
            f"{brain_decision.behavioral_recommendation} "
            "The naïve bridge combined this with liquidity and anomaly signals."
        )

        if st.session_state.simple_mode:
            st.success(f"**Twin's Advice:** {brain_decision.advice_vernacular}")
            if brain_decision.simulation_insight:
                st.info(f"💡 **Safety Check:** {brain_decision.simulation_insight}")

            with st.expander("See the technical breakdown"):
                col_dec_l, col_dec_r = st.columns(2)
                with col_dec_l:
                    st.markdown("##### Left Hemisphere: Math")
                    st.write(f"- Rationality: `{brain_decision.left_brain.analytical_score * 100:.1f}%`")
                    st.write(f"- Survival Runway: `{brain_decision.left_brain.survival_runway_weeks} weeks`")
                with col_dec_r:
                    st.markdown("##### Right Hemisphere: Context")
                    st.write(f"- Empathy: `{brain_decision.right_brain.intuitive_score * 100:.1f}%`")
                    st.write(f"- Macro Risk: `{brain_decision.right_brain.macro_risk_factor * 100:.0f}%`")
        else:
            col_dec_l, col_dec_r = st.columns(2)
            with col_dec_l:
                st.markdown("##### Left Hemisphere: Mathematical Logic")
                st.write(f"- Rationality Index: `{brain_decision.left_brain.analytical_score * 100:.1f}%`")
                st.write(f"- Minimum Projected Downside: `{format_zar(brain_decision.left_brain.min_projected_balance_zar)}`")
                st.write(f"- Safe Sweep Ceiling (10% Cap): `{format_zar(brain_decision.left_brain.deterministic_sweep_ceiling_zar)}`")
            with col_dec_r:
                st.markdown("##### Right Hemisphere: Context & Environment")
                st.write(f"- Empathy Score: `{brain_decision.right_brain.intuitive_score * 100:.1f}%`")
                st.write(f"- Deep Anomaly Detected: `{'YES' if brain_decision.right_brain.anomaly_detected else 'NO'}`")
                st.write(f"- Macroeconomic Risk Index: `{brain_decision.right_brain.macro_risk_factor * 100:.0f}%`")

            st.subheader("Prefrontal Executive Core: Stream of Consciousness")
            st.code(brain_decision.inner_monologue, language="markdown")
            if brain_decision.simulation_insight:
                st.info(f"**Simulation Insight:** {brain_decision.simulation_insight}")
            st.success(f"**Personalized Vernacular Coaching ({selected_lang}):** {brain_decision.advice_vernacular}")

    st.divider()

    # Real-Time Voice Assistant Integration
    st.subheader("Multilingual Vernacular Voice Assistant")
    voice_query_txt = st.text_input("Enter Voice Query or Message", value="Kunjani Twin yami, ngingenelwe u-R420 e-Bolt namhlanje, ngingayisebenzisa?")
    if st.button("Process Vernacular Query"):
        parsed = MultilingualFinancialAssistant.parse_vernacular_query(voice_query_txt)
        resp = MultilingualFinancialAssistant.generate_vernacular_message(
            selected_lang, "sweep_approved",
            sweep=42.0,
            balance=st.session_state.liquid_balance - 42.0
        )
        st.info(f"**Detected Intent:** {parsed['detected_intent']} | **Response:** {resp}")

# ===========================================================================
# MODULE 3: STATUTORY WEALTH & ASSET PROTECTION
# ===========================================================================
with main_tabs[2]:
    st.header("Statutory Wealth Optimization & Asset Protection")
    st.caption("Fiduciary compliance under SARS, the National Credit Act, and the Matrimonial Property Act.")

    stat_option = st.selectbox("Select Statutory Fiduciary Module", [
        "Two-Pot Retirement System Simulation (2024/2026 Rules)",
        "Section 11F Retirement Deductions & Carryover Tracker",
        "Section 12T Tax-Free Savings Account (TFSA) 40% Penalty Check",
        "NCA Regulation 23A Table 1 Affordability & Rate Shock Audit",
        "Matrimonial Accrual & Section 21 Insolvency Firewall",
        "Estate Planning & Will Drafting Engine"
    ])

    if stat_option == "Two-Pot Retirement System Simulation (2024/2026 Rules)":
        st.subheader("Two-Pot Retirement Bifurcation & SARS Directives")
        c1, c2, c3 = st.columns(3)
        with c1:
            vested_val = st.number_input("Vested Component (as at 31 Aug 2024, ZAR)", value=120000.0, step=5000.0)
        with c2:
            monthly_contrib = st.number_input("Monthly Contribution (ZAR)", value=2500.0, step=250.0)
        with c3:
            requested_withdr = st.number_input("Requested Savings Pot Withdrawal (ZAR)", value=8000.0, step=500.0)

        if st.button("Simulate Two-Pot Execution"):
            two_pot = SARSStatutoryCalculator.simulate_two_pot_system(
                vested_balance_as_at_aug_2024=vested_val,
                monthly_contribution=monthly_contrib,
                months_elapsed_since_sept_2024=6,
                requested_savings_withdrawal=requested_withdr
            )
            col_tp1, col_tp2, col_tp3 = st.columns(3)
            col_tp1.metric("Vested Pot (Protected)", format_zar(two_pot.vested_component_zar))
            col_tp2.metric("Savings Pot (1/3rd)", format_zar(two_pot.savings_component_zar))
            col_tp3.metric("Retirement Pot (2/3rds Locked)", format_zar(two_pot.retirement_component_zar))

            st.write(f"- **Seeding Capital Transferred:** `{format_zar(two_pot.seeding_capital_transferred_zar)}`")
            st.write(f"- **Tax Withheld via SARS Directive:** `{format_zar(two_pot.tax_withheld_zar)}` ({two_pot.estimated_marginal_tax_rate_pct:.0f}% marginal rate)")
            st.write(f"- **Net Payout Disbursed:** `{format_zar(two_pot.net_payout_zar)}`")
            st.info(two_pot.warning_or_guidance)

    elif stat_option == "Section 11F Retirement Deductions & Carryover Tracker":
        st.subheader("Section 11F Statutory Deduction Optimizer")
        remun = st.number_input("Annual Remuneration / Taxable Income (ZAR)", value=320000.0, step=10000.0)
        contrib = st.number_input("Annual Retirement Contributions (ZAR)", value=45000.0, step=1000.0)
        c_prior = st.number_input("Carried-Over Disallowed Contributions Prior (s11F(3), ZAR)", value=5000.0, step=500.0)

        if st.button("Calculate s11F Deduction"):
            s11f = SARSStatutoryCalculator.calculate_section_11f(remun, remun, contrib, c_prior)
            c_s1, c_s2 = st.columns(2)
            c_s1.metric("Allowable s11F Deduction", format_zar(s11f.allowable_deduction_zar))
            c_s2.metric("Disallowed Carryover (s11F(3))", format_zar(s11f.disallowed_excess_carryover_zar))
            st.success(s11f.guidance)

    elif stat_option == "Section 12T Tax-Free Savings Account (TFSA) 40% Penalty Check":
        st.subheader("Section 12T TFSA Cap & Penalty Check")
        c_cur = st.number_input("TFSA Contributions This Year (ZAR)", value=38000.0, step=1000.0)
        c_prior_tot = st.number_input("Prior Lifetime Contributions (ZAR)", value=140000.0, step=5000.0)

        if st.button("Audit Section 12T Compliance"):
            tfsa = SARSStatutoryCalculator.evaluate_tfsa_lifecycle(c_cur, c_prior_tot)
            if not tfsa.is_compliant:
                st.error(f"Statutory 40% Penalty Levied: {format_zar(tfsa.statutory_penalty_tax_zar)}")
            else:
                st.success("TFSA contributions fully compliant.")
            st.info(tfsa.warning)

    elif stat_option == "NCA Regulation 23A Table 1 Affordability & Rate Shock Audit":
        st.subheader("National Credit Act (NCA) Affordability Norms")
        gross_inc = st.number_input("Gross Monthly Income (ZAR)", value=18500.0, step=500.0)
        decl_exp = st.number_input("Declared Monthly Expenses (ZAR)", value=1600.0, step=100.0)
        debt_inst = st.number_input("Existing Monthly Debt Repayments (ZAR)", value=3200.0, step=100.0)

        if st.button("Run NCA Affordability Stress-Test"):
            nca = SARSStatutoryCalculator.evaluate_nca_affordability(
                gross_monthly_income=gross_inc,
                statutory_deductions=2800.0,
                declared_monthly_living_expenses=decl_exp,
                existing_monthly_debt_repayments=debt_inst,
                variable_debt_principal=120000.0,
                repo_rate_shock_bps=200
            )
            col_n1, col_n2 = st.columns(2)
            col_n1.metric("Table 1 Mandatory Expense Floor", format_zar(nca.table1_statutory_minimum_expense_zar))
            col_n2.metric("Discretionary Buffer (+200 bps Shock)", format_zar(nca.max_allowable_new_credit_installment_zar))
            st.info(nca.warning)

    elif stat_option == "Matrimonial Accrual & Section 21 Insolvency Firewall":
        st.subheader("Matrimonial Property Accrual & Section 21 Insolvency Audit")
        accrual_res = SouthAfricanMatrimonialEngine.calculate_matrimonial_accrual(
            spouse_a_name="Driver Sipho",
            spouse_b_name="Spouse",
            spouse_a_final_assets=st.session_state.assets,
            spouse_a_final_liabilities=st.session_state.debt,
            spouse_b_final_assets=st.session_state.spouse_wealth,
            spouse_b_final_liabilities=15000.0,
            cpi_at_commencement=100.0,
            cpi_at_dissolution=135.0
        )
        st.write(f"- **Enforceable Equalization Claim:** `{format_zar(accrual_res.payable_claim_zar)}` payable to `{accrual_res.claimant_spouse}`")
        st.info(accrual_res.summary)

        # Section 21 Insolvency Firewall
        s21 = SouthAfricanMatrimonialEngine.evaluate_section_21_insolvency_contagion(
            insolvent_spouse_name="Driver Sipho",
            solvent_spouse_name="Spouse",
            marital_regime=st.session_state.marital_regime,
            solvent_spouse_total_assets=st.session_state.spouse_wealth,
            solvent_spouse_proven_independent_assets=25000.0
        )
        st.warning(f"Section 21 Contagion Severity: **{s21.contagion_severity}**\n\n{s21.legal_defense_guidance}")

    elif stat_option == "Estate Planning & Will Drafting Engine":
        st.subheader("Estate Planning & Will Drafting Engine")
        estate_planner = EstatePlanner()
        fin_data = {
            "liquid_balance": st.session_state.liquid_balance,
            "emergency_pocket": st.session_state.emergency_pocket,
            "investments": st.session_state.investments,
            "debt": st.session_state.debt
        }
        liq = estate_planner.calculate_liquidation(fin_data)
        st.write(f"- **Net Estate Value:** `{format_zar(liq['net_estate'])}`")
        if st.button("Draft Legally Structured Will"):
            will_text = estate_planner.draft_will(st.session_state.preferred_name, liq["net_estate"])
            st.text_area("Last Will and Testament", value=will_text, height=220)

# ===========================================================================
# MODULE 4: ZERO-TRUST GUARDRAILS & FIDUCIARY VAULT
# ===========================================================================
with main_tabs[3]:
    st.header("Zero-Trust Guardrails & Fiduciary Vault")
    st.caption("Mathematical invariant enforcement, step-up 2FA challenge dialogs, and FAIS Record of Advice export.")

    col_v1, col_v2 = st.columns(2)
    with col_v1:
        st.subheader("Deterministic Safety Engine Stress-Tester")
        test_sweep = st.number_input("Proposed Micro-Sweep Amount (ZAR)", value=120.0, step=10.0)
        days_bill = st.number_input("Days to Next Fixed Debit Order", value=6, min_value=1)
        bill_due = st.number_input("Fixed Debit Amount Due (ZAR)", value=450.0, step=50.0)

        if st.button("Evaluate Guardrail Approval Invariants"):
            proposal = MicroSweepProposal(
                user_id=st.session_state.twin_id,
                current_liquid_balance=Decimal(str(st.session_state.liquid_balance)),
                proposed_micro_sweep=Decimal(str(test_sweep)),
                days_to_next_fixed_debit=int(days_bill),
                fixed_debit_amount_due=Decimal(str(bill_due))
            )
            res = DeterministicSafetyEngine.evaluate_sweep(proposal)
            if res.is_approved:
                st.success(f"Guardrail Approved: Sanitized execution amount: {format_zar(float(res.sanitized_amount_zar))}")
            else:
                st.error(f"Guardrail Clamped / Aborted: {res.rejection_or_clamp_reason}")

            if res.requires_step_up_2fa:
                st.warning("Action requires Step-Up 2FA Security PIN authentication.")

    with col_v2:
        st.subheader("Fiduciary Record of Advice (RoA) Export Engine")
        st.write("Generate an immutable, signed Section 9 Record of Advice for statutory archiving under FAIS Act 37 of 2002.")
        if st.button("Export Cryptographic Record of Advice (PDF)", type="primary"):
            roa_body = (
                f"FAIS STATUTORY RECORD OF ADVICE (SECTION 9)\n"
                f"Client Name: {st.session_state.preferred_name}\n"
                f"Digital Twin Identifier: {st.session_state.twin_id}\n"
                f"POPIA Pseudonym Token: {POPIAComplianceEngine.pseudonymize_identifier(st.session_state.twin_id)}\n"
                f"Date: {pd.Timestamp.now().isoformat()}\n"
                f"Regime: {st.session_state.marital_regime}\n"
                f"Verified Emergency Buffer: R{st.session_state.emergency_pocket:,.2f}\n"
                f"Zero-Hallucination Guardrails: ENFORCED\n"
            )
            document_dir = PROJECT_ROOT / "data" / "documents"
            document_dir.mkdir(parents=True, exist_ok=True)
            filename = (
                f"{st.session_state.twin_id}_{uuid.uuid4().hex[:8]}_record_of_advice.pdf"
            )
            pdf_path = export_to_pdf(
                roa_body, out_path=str(document_dir / filename)
            )
            st.success("Record of Advice created and added to this twin's vault.")

    st.subheader("Document vault")
    twin_prefix = f"{st.session_state.twin_id}_"
    twin_documents = [
        document
        for document in list_documents()
        if Path(document.path).name.startswith(twin_prefix)
    ]
    if not twin_documents:
        st.caption("No generated documents are stored for this twin yet.")
    for document in reversed(twin_documents):
        document_path = Path(document.path)
        if document_path.is_file():
            st.download_button(
                f"Download {document_path.name}",
                data=document_path.read_bytes(),
                file_name=document_path.name,
                mime="application/pdf",
                key=f"download_{document_path.name}",
                width="stretch",
            )
        else:
            st.warning(f"Archived file is no longer available: {document_path.name}")
