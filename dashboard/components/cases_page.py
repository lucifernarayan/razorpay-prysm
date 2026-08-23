"""
Streamlit Recovery Cases & Detailed Operational Case View Component.
Includes status filtering, case details, and vertical agent activity timelines.
"""

import streamlit as st
import pandas as pd
import json

def render_cases_page(ledger, agent_loop):
    st.markdown("## 🗂️ Recovery Cases & Operational Details")
    st.caption("Inspect individual case histories, verified ledger balances, and agent activity timelines.")

    cases = ledger.list_cases()
    if not cases:
        st.info("No cases currently stored in active ledger.")
        return

    # Filter controls
    st.sidebar.markdown("---")
    status_filter = st.sidebar.multiselect("Filter by State:", [s.value for s in set(c.state for c in cases)], default=[])

    filtered_cases = cases
    if status_filter:
        filtered_cases = [c for c in cases if c.state.value in status_filter]

    st.write(f"Showing **{len(filtered_cases)}** cases")

    case_options = {f"#{c.id} | {c.customer_name} | {c.state.value} | ₹{c.outstanding_balance_paise/100:.2f}": c.id for c in filtered_cases}
    selected_label = st.selectbox("Select Case to Inspect:", list(case_options.keys()))
    selected_id = case_options[selected_label]
    case = ledger.get_case(selected_id)
    events = ledger.get_events(selected_id)

    st.markdown("---")

    # Case Detail Header Cards
    h1, h2, h3, h4, h5 = st.columns(5)
    h1.metric("Case Reference", f"#{case.id}")
    h2.metric("Status", case.state.value)
    h3.metric("Order Value", f"₹{case.expected_amount_paise / 100:,.2f}")
    h4.metric("Verified Paid", f"₹{case.verified_paid_paise / 100:,.2f}")
    h5.metric("Outstanding", f"₹{case.outstanding_balance_paise / 100:,.2f}")

    t_overview, t_activity, t_ledger, t_payments, t_audit = st.tabs([
        "Overview",
        "Agent Activity Timeline",
        "Ledger Reconciliation",
        "Payment Links",
        "Audit Events"
    ])

    with t_overview:
        c1, c2 = st.columns(2)
        with c1:
            st.markdown("#### Customer & Order Information")
            st.write(f"**Customer Name:** {case.customer_name}")
            st.write(f"**Contact:** {case.customer_phone} | {case.customer_email}")
            st.write(f"**Merchant ID:** `{case.merchant_id}`")
            st.write(f"**Order Reference:** `{case.order_id}`")
            st.write(f"**Creation Date:** {case.created_at.strftime('%Y-%m-%d %H:%M:%S UTC')}")
        with c2:
            st.markdown("#### Dunning & Policy Status")
            st.write(f"**Attempt Count:** {case.attempt_count} / 3")
            st.write(f"**Promise-to-Pay Date:** {case.promise_date or 'None'}")
            st.write(f"**Cooldown Expiry:** {case.cooldown_until.strftime('%H:%M:%S UTC') if case.cooldown_until else 'Expired / Active'}")
            st.write(f"**Last Attempt:** {case.last_attempt_at.strftime('%H:%M:%S UTC') if case.last_attempt_at else 'None'}")

        st.markdown("#### Order Line Items")
        item_data = [{"Item Name": it.name, "Unit Price (₹)": f"₹{it.unit_price_paise/100:.2f}", "Quantity": it.quantity, "Total (₹)": f"₹{it.total_item_paise/100:.2f}"} for it in case.items]
        st.table(pd.DataFrame(item_data))

    with t_activity:
        st.markdown("#### 🤖 Operational Agent Activity Timeline")
        st.caption("Chronological execution trace of tool calls, risk scoring, and Action Gate decisions.")
        
        for idx, evt in enumerate(events):
            with st.expander(f"Step #{idx+1}: {evt.event_type} | {evt.timestamp.strftime('%H:%M:%S UTC')}"):
                st.write(f"**Event ID:** `{evt.event_id}`")
                st.write(f"**Type:** `{evt.event_type}`")
                st.code(json.dumps(evt.payload, indent=2), language="json")

    with t_ledger:
        st.markdown("#### ⚖️ Financial Reconciliation Model")
        st.markdown(f"""
        ```text
          Order Subtotal:      ₹{sum(it.total_item_paise for it in case.items)/100:,.2f}
        - Claimed Discount:    ₹{case.claimed_discount_paise/100:,.2f}
        -------------------------------------------------------------
        = Expected Total:      ₹{case.expected_amount_paise/100:,.2f}
        - Verified Paid:       ₹{case.verified_paid_paise/100:,.2f}
        -------------------------------------------------------------
        = OUTSTANDING BALANCE: ₹{case.outstanding_balance_paise/100:,.2f}
        ```
        """)

    with t_payments:
        st.markdown("#### 💳 Payment Interventions & Links")
        plink_events = [e for e in events if e.event_type == "ATTEMPT_LOGGED"]
        if plink_events:
            for p in plink_events:
                payload = p.payload
                st.write(f"• **Attempt #{payload.get('attempt_number')}:** Payment Link ID `{payload.get('payment_link_id')}` ({payload.get('short_url')})")
        else:
            st.info("No payment link interventions dispatched for this case yet.")

    with t_audit:
        st.markdown("#### 📜 Chronological Audit Log")
        st.json([e.model_dump(mode="json") for e in events])
