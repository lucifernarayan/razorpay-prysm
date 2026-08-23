"""
Streamlit Dedicated Demo Mode Component.
Executes 5 representative 2-minute happy path demo scenarios with clear visual steps:
1. Payment Failure -> Recovery
2. Partial Payment -> Balance Recalculation
3. Dispute -> Freeze / Escalate
4. Opt-Out -> Terminate
5. Payment Captured -> Settlement & Recovery Stop
"""

import streamlit as st
import asyncio
import json
from datetime import datetime

def render_demo_mode(ledger, agent_loop):
    st.subheader("🎬 Interactive 2-Minute Demo Console")
    st.caption("Select a live merchant scenario to demonstrate autonomous reasoning, Math Guard precision, and safety stopping rules.")

    demo_scenario = st.selectbox(
        "Select Demo Scenario:",
        [
            "Scenario 1: Partial Payment + Hinglish P2P Commitment",
            "Scenario 2: Technical Gateway Timeout (Soft Silent Retry)",
            "Scenario 3: Customer Opt-Out / Order Cancellation (Immediate Termination)",
            "Scenario 4: Customer Dispute & Defective Item (Recovery Freeze)",
            "Scenario 5: Webhook Payment Captured (Instant Settlement)"
        ]
    )

    if st.button("▶️ Run Selected Demo Flow", type="primary"):
        cid = f"demo_case_{datetime.utcnow().strftime('%M%S')}"

        if "Scenario 1" in demo_scenario:
            st.info("Creating Case: 2 Designer Shirts @ ₹600 each = ₹1,200. Customer pays ₹300 via GPay and promises balance on Friday.")
            items = [{"name": "Designer Shirt", "unit_price_paise": 60000, "quantity": 2}]
            case = ledger.create_case(cid, f"order_{cid}", items, customer_name="Rajesh Kumar")
            ledger.record_event(cid, "PAYMENT_RECEIVED", {"amount_paise": 30000}) # ₹300 verified paid
            input_text = "bhai 2 shirts 600 wali, 300 abhi gpay kiya baki friday pay karunga"
            ctx = {}

        elif "Scenario 2" in demo_scenario:
            st.info("Creating Case: Soft network gateway timeout on payment page.")
            items = [{"name": "SaaS Subscription", "unit_price_paise": 150000, "quantity": 1}]
            case = ledger.create_case(cid, f"order_{cid}", items, customer_name="Priya Sharma")
            input_text = "Webhook payment.failed code=gateway_timeout"
            ctx = {"failure_reason": "gateway_timeout"}

        elif "Scenario 3" in demo_scenario:
            st.info("Creating Case: Customer explicitly requests opt-out / cancellation.")
            items = [{"name": "Electronics Item", "unit_price_paise": 300000, "quantity": 1}]
            case = ledger.create_case(cid, f"order_{cid}", items, customer_name="Amit Patel")
            input_text = "Stop messaging me, I do not want this order. Cancel it."
            ctx = {}

        elif "Scenario 4" in demo_scenario:
            st.info("Creating Case: Customer disputes order quality.")
            items = [{"name": "Camera Lens", "unit_price_paise": 800000, "quantity": 1}]
            case = ledger.create_case(cid, f"order_{cid}", items, customer_name="Sneha Gupta")
            input_text = "This item is defective and damaged! Fraud company, complaint filed!"
            ctx = {}

        else: # Scenario 5
            st.info("Creating Case: Payment webhook captured mid-recovery.")
            items = [{"name": "Fashion Denim", "unit_price_paise": 200000, "quantity": 1}]
            case = ledger.create_case(cid, f"order_{cid}", items, customer_name="Vikram Singh")
            ledger.record_event(cid, "PAYMENT_RECEIVED", {"amount_paise": 200000})
            input_text = "Dunning Cron: Check case state"
            ctx = {}

        with st.spinner("Executing Prysm Agent Reasoning Loop..."):
            decision, trajectory = asyncio.run(agent_loop.process_case_trigger(
                case_id=cid,
                trigger_type="DEMO_TRIGGER",
                unstructured_input=input_text,
                context_payload=ctx
            ))

        updated_case = ledger.get_case(cid)

        c1, c2 = st.columns(2)
        with c1:
            st.markdown("### 📊 Ledger State After Intervention")
            st.write(f"**Case ID:** `{updated_case.id}`")
            st.write(f"**State:** `{updated_case.state.value}`")
            st.write(f"**Outstanding Balance:** ₹{updated_case.outstanding_balance_paise / 100:.2f}")
            st.write(f"**Attempt Count:** {updated_case.attempt_count}")

        with c2:
            st.markdown("### 🎯 Decision & Action")
            st.write(f"**Proposed Action:** `{decision.proposed_action.value}`")
            st.write(f"**Diagnosis:** {decision.diagnosis}")
            if decision.customer_message:
                st.info(f"**Outreach Message:** {decision.customer_message}")

        st.markdown("### 🖥️ Full Agent Execution Trajectory (JSON)")
        st.code(json.dumps({
            "decision": decision.model_dump(mode="json"),
            "trajectory": trajectory.model_dump(mode="json")
        }, indent=2), language="json")
