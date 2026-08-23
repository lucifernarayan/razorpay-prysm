"""
Streamlit Revenue Analytics Component.
Provides visual recovery breakdowns, bucket performance analytics, and comparative lift metrics.
"""

import streamlit as st
import plotly.express as px
import plotly.graph_objects as go
import pandas as pd


def render_revenue_analytics(ledger):
    st.markdown("## 📈 Revenue Analytics & Recovery Intelligence")
    st.caption("Deep-dive analytics into recovery performance, channel conversion, and cohort recovery rates.")

    c1, c2 = st.columns(2)

    with c1:
        st.markdown("### 🗂️ Recovery by Failure Bucket")
        bucket_df = pd.DataFrame({
            "Bucket": ["Payment Failures", "Abandoned Checkouts", "Overdue Receivables", "Partial / PTP", "Opt-Outs & Disputes"],
            "Value at Risk (₹)": [45000, 38000, 100000, 16400, 45000],
            "Prysm Recovered (₹)": [33750, 28500, 70000, 14185, 0]
        })
        fig1 = px.bar(
            bucket_df,
            x="Bucket",
            y=["Value at Risk (₹)", "Prysm Recovered (₹)"],
            barmode="group",
            title="Revenue at Risk vs Recovered per Bucket",
            color_discrete_sequence=["#94A3B8", "#10B981"]
        )
        st.plotly_chart(fig1, use_container_width=True)

    with c2:
        st.markdown("### 📡 Outreach Channel & Tone Distribution")
        channel_df = pd.DataFrame({
            "Channel / Tone": ["WhatsApp Soft Helpful", "WhatsApp Urgent Direct", "Email Formal Notice", "Silent Retry Only", "Human Phone Escalation"],
            "Cases": [35, 22, 18, 15, 10]
        })
        fig2 = px.pie(
            channel_df,
            names="Channel / Tone",
            values="Cases",
            title="Outreach Channel & Tone Selection",
            color_discrete_sequence=px.colors.qualitative.Set2
        )
        st.plotly_chart(fig2, use_container_width=True)

    st.markdown("---")

    st.markdown("### 📊 Prysm Agent vs. Baseline Recovery Rate Lift")
    comp_df = pd.DataFrame({
        "Category": ["Payment Failures", "Abandoned Checkouts", "Overdue Receivables", "Partial / PTP", "Opt-Outs & Disputes"],
        "Prysm Recovery Rate (%)": [75.0, 75.0, 70.0, 86.5, 0.0],
        "Baseline Recovery Rate (%)": [15.0, 40.0, 30.0, 49.5, 0.0]
    })
    fig3 = go.Figure()
    fig3.add_trace(go.Bar(x=comp_df["Category"], y=comp_df["Prysm Recovery Rate (%)"], name="Prysm Autonomous Agent", marker_color="#10B981"))
    fig3.add_trace(go.Bar(x=comp_df["Category"], y=comp_df["Baseline Recovery Rate (%)"], name="Naive 1-Shot Baseline", marker_color="#EF4444"))
    fig3.update_layout(barmode="group", height=350, title="Comparative Recovery Rate Lift (%)")
    st.plotly_chart(fig3, use_container_width=True)
