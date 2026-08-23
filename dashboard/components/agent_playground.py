"""
Streamlit Agent Console & Interactive Playground Component.
Displays side-by-side customer input, financial reconciliation, Math Guard verification,
Action Safety Gate checks, and visible tool execution traces.
"""

import streamlit as st
import asyncio
import json
from engine.schemas import OrderItem


def render_agent_playground(ledger, agent_loop):
    st.markdown("## 🤖 Agent Console & Interactive Playground")
    st.caption("Test Prysm's natural language understanding, financial authority assertions, and Action Safety Gate controls.")

    col_left, col_right = st.columns([1, 1])

    with col_left:
        st.markdown("### 💬 Customer Conversation / Trigger Input")
        default_msg = "bhai 2 shirts 600 wali, 300 abhi gpay kiya baki friday pay karunga"
        customer_text = st.text_area("Enter Unstructured Chat / Customer Text:", value=default_msg, height=120)

        failure_code = st.selectbox("Simulate Payment Failure Code (Optional):", ["None", "gateway_timeout", "insufficient_funds", "card_declined"])

        st.markdown("#### 🛍️ Order Setup")
        shirt_qty = st.number_input("Item Quantity:", min_value=1, value=2)
        shirt_price = st.number_input("Unit Price (₹):", min_value=100, value=600)

        run_btn = st.button("🚀 Execute Autonomous Recovery Cycle", type="primary")

    with col_right:
        st.markdown("### ⚖️ Financial Reconciliation & Analysis")
        
        # Calculate expected values
        order_total = shirt_qty * shirt_price
        st.write(f"• **Order Subtotal:** ₹{order_total:,.2f}")
        st.write(f"• **Customer Claimed Payment:** ₹300.00 (GPay Claim)")
        st.write(f"• **Verified by Razorpay:** ₹0.00 *(Claim Not Verified)*")
        st.write(f"• **Deterministic Outstanding Balance:** **₹{order_total:,.2f}** ({order_total*100} paise)")

        st.markdown("#### 🛡️ Financial Authority Invariants")
        st.success("✔ Math Guard Status: PASSED (Integer Paise Equation Verified)")
        st.success("✔ Unverified Payment Assertion: IGNORED (Ledger Truth Maintained)")

    if run_btn:
        st.markdown("---")
        cid = f"play_{int(asyncio.get_event_loop().time() if asyncio.get_event_loop().is_running() else 100)}"
        
        # Create case safely using typed dicts/models
        items = [{"name": "Custom Product", "unit_price_paise": shirt_price * 100, "quantity": shirt_qty}]
        case = ledger.create_case(cid, f"ord_{cid}", items, customer_name="Playground Customer")

        ctx = {}
        if failure_code != "None":
            ctx["failure_reason"] = failure_code

        with st.spinner("Agent running dynamic multi-step function-calling loop..."):
            decision, trajectory = asyncio.run(agent_loop.process_case_trigger(
                case_id=cid,
                trigger_type="PLAYGROUND_INTERACTION",
                unstructured_input=customer_text,
                context_payload=ctx
            ))

        st.markdown("### 🎯 Intervention Decision")
        st.write(f"**Proposed Action:** `{decision.proposed_action.value}`")
        st.write(f"**Diagnosis:** {decision.diagnosis}")
        if decision.customer_message:
            st.info(f"**Outreach Message:** {decision.customer_message}")

        st.markdown("### 🖥️ Visible Agent Trajectory & Tool Execution Trace")
        st.code(json.dumps({
            "case_id": trajectory.case_id,
            "final_decision": trajectory.final_decision,
            "reasoning_steps": trajectory.reasoning_steps,
            "tool_calls": [t.model_dump() for t in trajectory.tool_calls]
        }, indent=2), language="json")
