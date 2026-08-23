"""
Streamlit Live Console Component.
Features side-by-side view:
- Left: Unstructured chat / webhook input
- Center: Deterministic Ledger Truth & Math Guard balance
- Right (Dark Monospaced): Agent Trajectory & Tool Execution Trace
"""

import streamlit as st
import json
from datetime import datetime

def render_live_console(ledger, agent_loop):
    st.subheader("🤖 Live Autonomous Agent & Ledger Console")
    st.caption("Inspect live case triggers, entity extraction, Math Guard balance assertions, and visible tool call trajectories.")

    cases = ledger.list_cases()
    if not cases:
        st.info("No cases currently in ledger. Click below to create a sample case.")
        if st.button("➕ Create Sample Case (Partial Payment Hinglish)"):
            c = ledger.create_case(
                case_id="case_demo_101",
                order_id="order_demo_101",
                items=[
                    {"name": "Designer Denim Shirt", "unit_price_paise": 60000, "quantity": 2}
                ],
                customer_name="Rajesh Kumar",
                customer_phone="+919876543210"
            )
            st.rerun()
        return

    case_options = {f"{c.id} - {c.customer_name} ({c.state.value})": c.id for c in cases}
    selected_label = st.selectbox("Select Case to Inspect / Execute:", list(case_options.keys()))
    selected_id = case_options[selected_label]
    case = ledger.get_case(selected_id)

    col1, col2 = st.columns([1, 1])

    with col1:
        st.markdown("### 📋 Case & Ledger Snapshot")
        st.write(f"**Case ID:** `{case.id}`")
        st.write(f"**Customer:** {case.customer_name} ({case.customer_phone})")
        st.write(f"**State:** `{case.state.value}`")
        st.write(f"**Expected Total:** ₹{case.expected_amount_paise / 100:.2f} ({case.expected_amount_paise} paise)")
        st.write(f"**Verified Paid:** ₹{case.verified_paid_paise / 100:.2f} ({case.verified_paid_paise} paise)")
        st.write(f"**Outstanding Balance:** ₹{case.outstanding_balance_paise / 100:.2f} ({case.outstanding_balance_paise} paise)")
        st.write(f"**Attempt Count:** {case.attempt_count} / 3")

    with col2:
        st.markdown("### 📥 Trigger Interventions")
        trigger_text = st.text_area(
            "Enter Unstructured Chat / Customer Message:",
            value="bhai 2 shirts 600 wali, ek cancel kar do. 300 abhi gpay kiya baki friday pay karunga"
        )
        failure_code = st.selectbox("Simulate Payment Failure Code (Optional):", ["None", "gateway_timeout", "insufficient_funds", "card_declined"])

        if st.button("🚀 Process Trigger with Prysm Agent"):
            ctx = {}
            if failure_code != "None":
                ctx["failure_reason"] = failure_code

            with st.spinner("Agent executing multi-step reasoning loop..."):
                import asyncio
                decision, trajectory = asyncio.run(agent_loop.process_case_trigger(
                    case_id=case.id,
                    trigger_type="STREAMLIT_TRIGGER",
                    unstructured_input=trigger_text,
                    context_payload=ctx
                ))

            st.success(f"Agent Final Decision: `{decision.proposed_action.value}`")
            if decision.customer_message:
                st.info(f"Generated Outreach: {decision.customer_message}")

            # Dark Monospaced Trajectory Console
            st.markdown("### 🖥️ Visible Agent Trajectory & Tool Execution Trace")
            trajectory_data = {
                "case_id": trajectory.case_id,
                "final_decision": trajectory.final_decision,
                "reasoning_steps": trajectory.reasoning_steps,
                "tool_calls": [t.model_dump() for t in trajectory.tool_calls]
            }
            st.code(json.dumps(trajectory_data, indent=2), language="json")
