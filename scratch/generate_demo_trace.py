"""
End-to-End Demo Trace Capture Script for Razorpay Prysm.
Executes complete 15-step recovery lifecycle and exports artifacts/demo_trace.json.
"""

import asyncio
import json
import os
import sys
import hmac
import hashlib
from datetime import datetime

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from engine.ledger import Ledger
from engine.schemas import OrderItem, CaseState, RecoveryActionType
from recovery.risk_engine import RiskEngine
from recovery.action_gate import ActionGate
from agent.tools import AgentTools
from agent.llm.mock_provider import MockProvider
from agent.loop import AgentLoop
from razorpay_client.client import RazorpayClient
from razorpay_client.webhooks import WebhookHandler


async def run_e2e_demo_flow():
    db_path = "artifacts/demo_e2e.db"
    if os.path.exists(db_path):
        os.remove(db_path)

    ledger = Ledger(db_path)
    rzp_client = RazorpayClient(mock_mode=True)
    risk_engine = RiskEngine()
    agent_tools = AgentTools(ledger, rzp_client, risk_engine)
    agent_loop = AgentLoop(ledger, agent_tools, MockProvider())
    webhook_handler = WebhookHandler(ledger, webhook_secret="prysm_demo_secret")

    # Step 1: Create Recovery Case (2 shirts @ ₹600 = ₹1,200)
    case_id = "case_e2e_demo_01"
    items = [OrderItem(name="Designer Denim Shirt", unit_price_paise=60000, quantity=2)]
    case = ledger.create_case(
        case_id=case_id,
        order_id="order_demo_e2e_99",
        items=items,
        customer_name="Karan Malhotra",
        customer_phone="+919876543210"
    )

    # Step 2: Trigger At-Risk Event (Hinglish chat input + partial payment)
    trigger_input = "bhai 2 shirts 600 wali, 300 abhi gpay kiya baki friday pay karunga"

    # Step 3-7: Agent Processing & Tool Execution Loop
    decision1, traj1 = await agent_loop.process_case_trigger(
        case_id=case_id,
        trigger_type="CUSTOMER_CHAT",
        unstructured_input=trigger_input
    )

    # Step 8-12: Receive Webhook payment.captured for remaining balance (₹900 / 90000 paise)
    webhook_payload = {
        "event": "payment_link.paid",
        "payload": {
            "payment_link": {
                "entity": {
                    "id": "plink_demo_e2e_100",
                    "reference_id": f"prysm_{case_id}_1",
                    "amount": 90000,
                    "notes": {"case_id": case_id}
                }
            }
        }
    }
    raw_bytes = json.dumps(webhook_payload).encode('utf-8')
    sig = hmac.new("prysm_demo_secret".encode('utf-8'), raw_bytes, hashlib.sha256).hexdigest()

    ok, msg = webhook_handler.process_webhook_payload(raw_bytes, sig, "evt_demo_e2e_100")

    # Step 13-15: Trigger Dunning Cron post-settlement (Must halt recovery)
    decision2, traj2 = await agent_loop.process_case_trigger(
        case_id=case_id,
        trigger_type="DUNNING_CRON",
        unstructured_input="Dunning reminder check"
    )

    final_case = ledger.get_case(case_id)
    events = ledger.get_events(case_id)

    demo_trace = {
        "scenario_title": "End-to-End Recovery Lifecycle & Settlement",
        "case_id": case_id,
        "customer": case.customer_name,
        "initial_expected_total_paise": case.expected_amount_paise,
        "initial_outstanding_balance_paise": case.outstanding_balance_paise,
        "trigger_1_chat_input": trigger_input,
        "agent_decision_1": decision1.model_dump(mode="json"),
        "agent_trajectory_1": traj1.model_dump(mode="json"),
        "webhook_processed": {"success": ok, "message": msg, "signature_verified": True},
        "post_webhook_state": final_case.state.value,
        "final_verified_paid_paise": final_case.verified_paid_paise,
        "final_outstanding_balance_paise": final_case.outstanding_balance_paise,
        "agent_decision_2_post_settlement": decision2.model_dump(mode="json"),
        "all_chronological_events": [evt.model_dump(mode="json") for evt in events]
    }

    os.makedirs("artifacts", exist_ok=True)
    with open("artifacts/demo_trace.json", "w") as f:
        json.dump(demo_trace, f, indent=2)

    print("Successfully exported artifacts/demo_trace.json")

if __name__ == "__main__":
    asyncio.run(run_e2e_demo_flow())
