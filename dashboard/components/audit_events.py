"""
Streamlit Audit & Events Explorer Component.
Displays professional, searchable event telemetry from the append-only SQLite event store.
"""

import streamlit as st
import json
import pandas as pd


def render_audit_events(ledger):
    st.markdown("## 📜 Audit & Telemetry Event Explorer")
    st.caption("Immutable chronological event logs from SQLite event-sourced sub-ledger.")

    cases = ledger.list_cases()
    if not cases:
        st.info("No events logged in active sub-ledger.")
        return

    all_events = []
    for c in cases:
        all_events.extend(ledger.get_events(c.id))

    all_events.sort(key=lambda x: x.timestamp, reverse=True)

    # Filter controls
    f_col1, f_col2 = st.columns(2)
    with f_col1:
        search_query = st.text_input("🔍 Search Event ID / Case ID / Payload:", "")
    with f_col2:
        event_types = list(set(e.event_type for e in all_events))
        selected_types = st.multiselect("Filter by Event Type:", event_types, default=[])

    filtered_events = all_events
    if selected_types:
        filtered_events = [e for e in filtered_events if e.event_type in selected_types]
    if search_query:
        sq = search_query.lower()
        filtered_events = [e for e in filtered_events if sq in e.event_id.lower() or sq in e.case_id.lower() or sq in str(e.payload).lower()]

    st.write(f"Showing **{len(filtered_events)}** matching events")

    # Table overview
    table_rows = []
    for e in filtered_events[:25]:
        table_rows.append({
            "Timestamp": e.timestamp.strftime("%Y-%m-%d %H:%M:%S UTC"),
            "Event ID": e.event_id,
            "Case ID": f"#{e.case_id}",
            "Event Type": e.event_type,
            "Summary": str(e.payload)[:60] + "..."
        })

    st.table(pd.DataFrame(table_rows))

    st.markdown("### 🔍 Raw Event Payload Inspection")
    if filtered_events:
        evt_options = {f"{e.event_id} | {e.event_type} | #{e.case_id}": idx for idx, e in enumerate(filtered_events[:25])}
        sel_evt_label = st.selectbox("Select Event to Inspect Raw Payload:", list(evt_options.keys()))
        selected_event = filtered_events[evt_options[sel_evt_label]]

        st.json(selected_event.model_dump(mode="json"))
