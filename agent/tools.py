"""
Autonomous Agent Tool Suite for Razorpay Prysm.
Contains 9 concrete executable tools allowing the agent to inspect cases,
query ledgers, calculate math guard assertions, assess risk profiles, test action gates,
dispatch payment links, schedule promise-to-pay followups, terminate, or escalate.
"""

from typing import Dict, Any, List, Optional
from datetime import datetime

from engine.ledger import Ledger
from engine.math_guard import calculate_and_verify_balance, MathValidationError
from engine.schemas import OrderItem, CaseState, RecoveryActionType
from recovery.risk_engine import RiskEngine
from recovery.action_gate import ActionGate
from razorpay_client.client import RazorpayClient


class AgentTools:
    def __init__(self, ledger: Ledger, rzp_client: RazorpayClient, risk_engine: RiskEngine):
        self.ledger = ledger
        self.rzp_client = rzp_client
        self.risk_engine = risk_engine

    # Tool 1: inspect_case
    def inspect_case(self, case_id: str) -> Dict[str, Any]:
        """Fetches chronological event history and current case state."""
        case = self.ledger.get_case(case_id)
        if not case:
            return {"error": f"Case {case_id} not found"}
        events = self.ledger.get_events(case_id)
        return {
            "case": case.model_dump(mode="json"),
            "event_count": len(events),
            "events": [evt.model_dump(mode="json") for evt in events]
        }

    # Tool 2: query_ledger
    def query_ledger(self, case_id: str) -> Dict[str, Any]:
        """Fetches verified outstanding balance and breakdown in integer paise."""
        case = self.ledger.get_case(case_id)
        if not case:
            return {"error": f"Case {case_id} not found"}
        return {
            "case_id": case.id,
            "state": case.state.value,
            "expected_amount_paise": case.expected_amount_paise,
            "verified_paid_paise": case.verified_paid_paise,
            "outstanding_balance_paise": case.outstanding_balance_paise,
            "attempt_count": case.attempt_count
        }

    # Tool 3: calculate_math_guard
    def calculate_math_guard(
        self,
        case_id: str,
        items: List[Dict[str, Any]],
        claimed_discount_paise: int = 0,
        verified_paid_paise: int = 0
    ) -> Dict[str, Any]:
        """Executes Math Guard deterministic balance calculation."""
        try:
            order_items = [OrderItem(**it) for it in items]
            expected_total, outstanding = calculate_and_verify_balance(
                order_items, claimed_discount_paise, verified_paid_paise
            )
            return {
                "success": True,
                "expected_total_paise": expected_total,
                "outstanding_balance_paise": outstanding
            }
        except MathValidationError as e:
            return {"success": False, "error": str(e)}

    # Tool 4: assess_risk_profile
    def assess_risk_profile(self, case_id: str, context_payload: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """Calculates churn risk, default risk, dynamic discount limits, and recommended channel/tone."""
        case = self.ledger.get_case(case_id)
        if not case:
            return {"error": f"Case {case_id} not found"}
        profile = self.risk_engine.calculate_risk_profile(case, context_payload or {})
        return profile.model_dump(mode="json")

    # Tool 5: check_action_gate
    def check_action_gate(self, case_id: str, proposed_action: str) -> Dict[str, Any]:
        """Validates proposed action against safety stopping rules and local DB idempotency locks."""
        case = self.ledger.get_case(case_id)
        if not case:
            return {"error": f"Case {case_id} not found"}
        action_enum = RecoveryActionType(proposed_action)
        gate_res = ActionGate.validate_and_authorize(case, action_enum, self.ledger)
        return gate_res.model_dump(mode="json")

    # Tool 6: dispatch_payment_link
    async def dispatch_payment_link(self, case_id: str, amount_paise: int, description: str) -> Dict[str, Any]:
        """Dispatches Razorpay Payment Link POST request."""
        case = self.ledger.get_case(case_id)
        if not case:
            return {"error": f"Case {case_id} not found"}

        # Perform Action Gate check first
        gate_res = ActionGate.validate_and_authorize(case, RecoveryActionType.PAYMENT_LINK_DISPATCH, self.ledger)
        if not gate_res.approved:
            return {"success": False, "gate_denied": True, "reason": gate_res.reason}

        attempt_num = case.attempt_count + 1
        link_res = await self.rzp_client.create_payment_link(
            case_id=case_id,
            amount_paise=amount_paise,
            description=description,
            attempt_number=attempt_num,
            customer_name=case.customer_name,
            customer_phone=case.customer_phone,
            customer_email=case.customer_email
        )

        # Log attempt on ledger
        cooldown_until = datetime.utcnow()
        self.ledger.record_event(
            case_id=case_id,
            event_type="ATTEMPT_LOGGED",
            payload={
                "attempt_number": attempt_num,
                "action_type": RecoveryActionType.PAYMENT_LINK_DISPATCH.value,
                "payment_link_id": link_res.get("id"),
                "short_url": link_res.get("short_url"),
                "cooldown_until": cooldown_until.isoformat()
            }
        )
        return {"success": True, "payment_link": link_res}

    # Tool 7: schedule_promise_to_pay
    def schedule_promise_to_pay(self, case_id: str, promise_date: str, expected_amount_paise: int) -> Dict[str, Any]:
        """Logs Promise-to-Pay event and transitions case state to PROMISED_TO_PAY."""
        case = self.ledger.get_case(case_id)
        if not case:
            return {"error": f"Case {case_id} not found"}

        self.ledger.record_event(
            case_id=case_id,
            event_type="PROMISE_TO_PAY_LOGGED",
            payload={"promise_date": promise_date, "expected_amount_paise": expected_amount_paise}
        )
        return {"success": True, "state": CaseState.PROMISED_TO_PAY.value, "promise_date": promise_date}

    # Tool 8: terminate_case
    def terminate_case(self, case_id: str, reason: str) -> Dict[str, Any]:
        """Logs termination event and transitions case to TERMINATED_BY_USER."""
        case = self.ledger.get_case(case_id)
        if not case:
            return {"error": f"Case {case_id} not found"}

        self.ledger.record_event(
            case_id=case_id,
            event_type="TERMINATION_LOGGED",
            payload={"reason": reason}
        )
        return {"success": True, "state": CaseState.TERMINATED_BY_USER.value}

    # Tool 9: escalate_to_human
    def escalate_to_human(self, case_id: str, escalation_reason: str) -> Dict[str, Any]:
        """Escalates case to human ops or logs dispute."""
        case = self.ledger.get_case(case_id)
        if not case:
            return {"error": f"Case {case_id} not found"}

        if "dispute" in escalation_reason.lower():
            self.ledger.record_event(
                case_id=case_id,
                event_type="DISPUTE_LOGGED",
                payload={"reason": escalation_reason}
            )
            state = CaseState.DISPUTED.value
        else:
            self.ledger.record_event(
                case_id=case_id,
                event_type="STATE_CHANGED",
                payload={"new_state": CaseState.ESCALATED_MAX_ATTEMPTS.value, "reason": escalation_reason}
            )
            state = CaseState.ESCALATED_MAX_ATTEMPTS.value

        return {"success": True, "state": state, "reason": escalation_reason}
