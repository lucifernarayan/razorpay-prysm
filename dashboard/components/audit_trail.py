"""
Streamlit Audit Trail Component.
Displays chronological telemetry event logs from SQLite event store with dark monospaced viewer.
"""

import streamlit as st
import json

def render_audit_trail(ledger):
    st.subheader("📜 Event Telemetry & Audit Log")
    st.caption("Chronological, immutable event store records from SQLite ledger.")

    cases = ledger.list_cases()
    if not cases:
        st.info("No events logged yet.")
        return

    case_ids = [c.id for c in cases]
    selected_case = st.selectbox("Select Case to View Audit Events:", case_ids)

    if selected_case:
        events = ledger.get_events(selected_case)
        st.write(f"Total Logged Events: **{len(events)}**")

        for idx, evt in enumerate(reversed(events)):
            with st.expander(f"Event #{len(events)-idx}: {evt.event_type} | {evt.timestamp.strftime('%H:%M:%S UTC')}"):
                st.write(f"**Event ID:** `{evt.event_id}`")
                st.write(f"**Event Type:** `{evt.event_type}`")
                st.write(f"**Timestamp:** `{evt.timestamp.isoformat()}`")
                st.markdown("**Payload Data:**")
                st.code(json.dumps(evt.payload, indent=2), language="json")
