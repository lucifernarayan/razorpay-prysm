"""
Razorpay Prysm - Revenue Recovery Operations Console (Streamlit Dashboard).
Fintech-grade operations interface with Razorpay design aesthetics, complete navigation,
and live operational telemetry.
"""

import streamlit as st
import os
import sys

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from engine.ledger import Ledger
from recovery.risk_engine import RiskEngine
from agent.tools import AgentTools
from agent.llm.base import BaseLLMProvider
from agent.llm.mock_provider import MockProvider
from agent.llm.groq_provider import GroqProvider
from agent.loop import AgentLoop
from razorpay_client.client import RazorpayClient

from dashboard.components.overview_page import render_overview_page
from dashboard.components.cases_page import render_cases_page
from dashboard.components.agent_playground import render_agent_playground
from dashboard.components.revenue_analytics import render_revenue_analytics
from dashboard.components.ptp_page import render_ptp_page
from dashboard.components.audit_events import render_audit_events
from dashboard.components.benchmark_page import render_benchmark_page
from dashboard.components.system_health import render_system_health
from dashboard.components.demo_mode import render_demo_mode

st.set_page_config(
    page_title="Razorpay Prysm - Revenue Recovery Operations",
    page_icon="⚡",
    layout="wide"
)

# Custom CSS for Razorpay-inspired Fintech Aesthetic
st.markdown("""
<style>
    .main-header {
        font-size: 2.0rem;
        font-weight: 700;
        color: #0C1A30;
        margin-bottom: 0.1rem;
    }
    .sub-header {
        font-size: 0.95rem;
        color: #4B5563;
        margin-bottom: 1.0rem;
    }
    .badge-bar {
        margin-bottom: 1.5rem;
    }
    .mode-badge {
        background-color: #EFF6FF;
        color: #1E40AF;
        padding: 0.35rem 0.85rem;
        border-radius: 6px;
        font-weight: 600;
        font-size: 0.82rem;
        border: 1px solid #BFDBFE;
        display: inline-block;
        margin-right: 0.5rem;
    }
    .stMetric {
        background-color: #F8FAFC;
        padding: 0.9rem;
        border-radius: 8px;
        border: 1px solid #E2E8F0;
    }
</style>
""", unsafe_allow_html=True)


@st.cache_resource
def get_system_components():
    ledger = Ledger("prysm_app.db")
    rzp_client = RazorpayClient()
    risk_engine = RiskEngine()
    agent_tools = AgentTools(ledger, rzp_client, risk_engine)
    
    groq_key = os.environ.get("GROQ_API_KEY")
    if groq_key:
        provider = GroqProvider(api_key=groq_key)
    else:
        provider = MockProvider()

    agent_loop = AgentLoop(ledger, agent_tools, provider)
    return ledger, agent_loop, rzp_client, provider


def main():
    ledger, agent_loop, rzp_client, provider = get_system_components()

    # Sidebar Navigation Architecture
    st.sidebar.markdown("## ⚡ PRYSM")
    st.sidebar.caption("Revenue Recovery Operations")

    nav_selection = st.sidebar.radio(
        "Navigation",
        [
            "📊 Overview",
            "🎬 2-Min Demo Console",
            "🗂️ Recovery Cases",
            "🤖 Agent Playground",
            "📈 Revenue Analytics",
            "🤝 Promise-to-Pay",
            "📜 Audit & Events",
            "⚡ Benchmark Suite",
            "🩺 System Health"
        ]
    )

    st.sidebar.markdown("---")
    mode_label = rzp_client.get_execution_mode()
    provider_name = provider.__class__.__name__
    st.sidebar.markdown(f"**Environment:** `{mode_label}`")
    st.sidebar.markdown(f"**LLM Provider:** `{provider_name}`")

    # Header Banner
    st.markdown('<div class="main-header">⚡ Razorpay Prysm</div>', unsafe_allow_html=True)
    st.markdown('<div class="sub-header">Autonomous Agentic Revenue-Recovery Engine & Promise-to-Pay Infrastructure</div>', unsafe_allow_html=True)
    st.markdown(f'<div class="badge-bar"><span class="mode-badge">ENVIRONMENT: {mode_label}</span><span class="mode-badge">LLM: {provider_name}</span></div>', unsafe_allow_html=True)

    # Route navigation selection safely without tracebacks
    try:
        if nav_selection == "📊 Overview":
            render_overview_page(ledger, agent_loop)
        elif nav_selection == "🎬 2-Min Demo Console":
            render_demo_mode(ledger, agent_loop)
        elif nav_selection == "🗂️ Recovery Cases":
            render_cases_page(ledger, agent_loop)
        elif nav_selection == "🤖 Agent Playground":
            render_agent_playground(ledger, agent_loop)
        elif nav_selection == "📈 Revenue Analytics":
            render_revenue_analytics(ledger)
        elif nav_selection == "🤝 Promise-to-Pay":
            render_ptp_page(ledger)
        elif nav_selection == "📜 Audit & Events":
            render_audit_events(ledger)
        elif nav_selection == "⚡ Benchmark Suite":
            render_benchmark_page()
        elif nav_selection == "🩺 System Health":
            render_system_health(ledger, rzp_client, provider)
    except Exception as e:
        st.error("An operational error occurred while rendering the console page.")
        with st.expander("Developer Diagnostic Details"):
            st.exception(e)


if __name__ == "__main__":
    main()
