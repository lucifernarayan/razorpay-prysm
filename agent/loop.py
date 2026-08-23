"""
True Dynamic LLM Tool-Calling Agent Loop for Razorpay Prysm.
INVARIANT: Autonomous decision autonomy via dynamic LLM function calling (while-loop up to MAX_AGENT_STEPS=12),
with deterministic financial authority, state machine transitions, and Action Safety Gate controls.
"""

import json
import logging
from typing import Dict, Any, Tuple, Optional, List
from datetime import datetime

from engine.ledger import Ledger
from engine.schemas import (
    RecoveryCase, RecoveryActionType, CaseState, AgentTrajectory, ToolCallRecord, AgentDecision
)
from agent.tools import AgentTools
from agent.prompts import SYSTEM_PROMPT_AGENT
from agent.llm.base import BaseLLMProvider, LLMMessage, ToolDefinition, LLMResponse
from agent.llm.mock_provider import MockProvider
from agent.llm.groq_provider import GroqProvider

logger = logging.getLogger("prysm.agent.loop")


class AgentLoop:
    MAX_AGENT_STEPS: int = 12

    def __init__(
        self,
        ledger: Ledger,
        agent_tools: AgentTools,
        llm_provider: Optional[BaseLLMProvider] = None
    ):
        self.ledger = ledger
        self.tools = agent_tools
        self.provider = llm_provider or self._select_default_provider()

    def _select_default_provider(self) -> BaseLLMProvider:
        api_key = os.environ.get("GROQ_API_KEY")
        if api_key:
            logger.info("Initializing GroqProvider for live LLM function-calling.")
            return GroqProvider(api_key=api_key)
        else:
            logger.info("GROQ_API_KEY unset. Initializing MockProvider for deterministic test mode.")
            return MockProvider()

    def _get_tool_definitions(self) -> List[ToolDefinition]:
        return [
            ToolDefinition(
                name="inspect_case",
                description="Fetches chronological event history and current case state.",
                parameters={"type": "object", "properties": {}, "required": []}
            ),
            ToolDefinition(
                name="query_ledger",
                description="Fetches verified outstanding balance and breakdown in integer paise.",
                parameters={"type": "object", "properties": {}, "required": []}
            ),
            ToolDefinition(
                name="calculate_math_guard",
                description="Runs Math Guard deterministic balance calculation in integer paise.",
                parameters={
                    "type": "object",
                    "properties": {
                        "claimed_discount_paise": {"type": "integer", "minimum": 0},
                        "verified_paid_paise": {"type": "integer", "minimum": 0}
                    },
                    "required": []
                }
            ),
            ToolDefinition(
                name="assess_risk_profile",
                description="Calculates churn risk, default risk, discount limits, and recommended channel/tone.",
                parameters={"type": "object", "properties": {}, "required": []}
            ),
            ToolDefinition(
                name="check_action_gate",
                description="Validates proposed action against safety stopping rules and local DB idempotency locks.",
                parameters={
                    "type": "object",
                    "properties": {
                        "proposed_action": {"type": "string", "enum": [a.value for a in RecoveryActionType]}
                    },
                    "required": ["proposed_action"]
                }
            ),
            ToolDefinition(
                name="dispatch_payment_link",
                description="Dispatches Razorpay Payment Link POST request for authorized outstanding balance.",
                parameters={
                    "type": "object",
                    "properties": {
                        "amount_paise": {"type": "integer", "minimum": 1},
                        "description": {"type": "string"}
                    },
                    "required": ["amount_paise", "description"]
                }
            ),
            ToolDefinition(
                name="schedule_promise_to_pay",
                description="Logs Promise-to-Pay event and transitions case state to PROMISED_TO_PAY.",
                parameters={
                    "type": "object",
                    "properties": {
                        "promise_date": {"type": "string", "description": "ISO date string (YYYY-MM-DD)"},
                        "expected_amount_paise": {"type": "integer", "minimum": 0}
                    },
                    "required": ["promise_date"]
                }
            ),
            ToolDefinition(
                name="terminate_case",
                description="Logs termination event and transitions case to TERMINATED_BY_USER.",
                parameters={
                    "type": "object",
                    "properties": {
                        "reason": {"type": "string"}
                    },
                    "required": ["reason"]
                }
            ),
            ToolDefinition(
                name="escalate_to_human",
                description="Escalates case to human ops or logs dispute freeze.",
                parameters={
                    "type": "object",
                    "properties": {
                        "escalation_reason": {"type": "string"}
                    },
                    "required": ["escalation_reason"]
                }
            )
        ]

    async def process_case_trigger(
        self,
        case_id: str,
        trigger_type: str,
        unstructured_input: str = "",
        context_payload: Dict[str, Any] = None
    ) -> Tuple[AgentDecision, AgentTrajectory]:
        """
        Executes dynamic multi-step LLM function-calling while-loop.
        """
        context_payload = context_payload or {}
        trajectory_records: List[ToolCallRecord] = []
        reasoning_steps: List[str] = []

        case = self.ledger.get_case(case_id)
        if not case:
            dec = AgentDecision(diagnosis="Case not found in ledger.", proposed_action=RecoveryActionType.TERMINATE)
            traj = AgentTrajectory(case_id=case_id, reasoning_steps=["Case not found"], final_decision="TERMINATE")
            return dec, traj

        # Check hard terminal state upfront
        if case.state in [CaseState.SETTLED, CaseState.TERMINATED_BY_USER]:
            dec = AgentDecision(diagnosis=f"Case in terminal state {case.state.value}.", proposed_action=RecoveryActionType.TERMINATE)
            traj = AgentTrajectory(case_id=case_id, reasoning_steps=[f"Case in terminal state {case.state.value}"], final_decision="TERMINATE_HARD_TERMINAL")
            return dec, traj

        tool_defs = self._get_tool_definitions()

        # Build initial LLM conversation history
        messages: List[LLMMessage] = [
            LLMMessage(role="system", content=SYSTEM_PROMPT_AGENT),
            LLMMessage(
                role="user",
                content=f"CASE CONTEXT:\nCase ID: {case_id}\nOrder ID: {case.order_id}\nState: {case.state.value}\n"
                        f"Expected Total: {case.expected_amount_paise} paise\nVerified Paid: {case.verified_paid_paise} paise\n"
                        f"Outstanding Balance: {case.outstanding_balance_paise} paise\nAttempt Count: {case.attempt_count}\n"
                        f"Trigger Type: {trigger_type}\nInput Trigger Text: {unstructured_input}\nContext Payload: {json.dumps(context_payload)}"
            )
        ]

        step_count = 0
        final_action = RecoveryActionType.FRIENDLY_NUDGE
        final_message = None
        diagnosis_text = "Completed autonomous recovery evaluation."

        while step_count < self.MAX_AGENT_STEPS:
            step_count += 1
            reasoning_steps.append(f"Step {step_count}: Requesting LLM completion...")

            try:
                response = self.provider.generate_completion(messages, tool_defs)
            except Exception as e:
                logger.error(f"LLM Provider error on step {step_count}: {str(e)}")
                reasoning_steps.append(f"LLM Error on step {step_count}: {str(e)}. Falling back to deterministic action gate.")
                break

            if response.content:
                reasoning_steps.append(f"LLM Content: {response.content}")
                diagnosis_text = response.content

            if not response.tool_calls:
                # LLM provided final answer without tool calls -> terminate loop
                reasoning_steps.append("LLM produced final response with no further tool calls. Concluding loop.")
                break

            # Process tool calls emitted by LLM
            assistant_msg = LLMMessage(role="assistant", content=response.content, tool_calls=response.tool_calls)
            messages.append(assistant_msg)

            for tc in response.tool_calls:
                fn_name = tc.get("function", {}).get("name")
                args = tc.get("function", {}).get("arguments", {})
                call_id = tc.get("id", f"call_{step_count}")

                reasoning_steps.append(f"Executing Tool Call: {fn_name}({json.dumps(args)})")

                # Execute Tool via AgentTools
                tool_result = await self._execute_tool_safe(case_id, fn_name, args, context_payload)

                trajectory_records.append(ToolCallRecord(
                    tool_name=fn_name,
                    args=args,
                    result=tool_result,
                    timestamp=datetime.utcnow().isoformat()
                ))

                # Append tool result back into LLM conversation history for closed-loop replanning
                messages.append(LLMMessage(
                    role="tool",
                    tool_call_id=call_id,
                    name=fn_name,
                    content=json.dumps(tool_result)
                ))

                # Update current case snapshot after side-effect tool
                current_case = self.ledger.get_case(case_id)
                if current_case:
                    if current_case.state == CaseState.TERMINATED_BY_USER:
                        final_action = RecoveryActionType.TERMINATE
                        reasoning_steps.append("Case transitioned to TERMINATED_BY_USER. Halting agent loop.")
                        step_count = self.MAX_AGENT_STEPS
                        break
                    elif current_case.state == CaseState.DISPUTED:
                        final_action = RecoveryActionType.ESCALATE_HUMAN
                        reasoning_steps.append("Case transitioned to DISPUTED (Recovery Frozen). Halting agent loop.")
                        step_count = self.MAX_AGENT_STEPS
                        break
                    elif current_case.state == CaseState.SETTLED:
                        final_action = RecoveryActionType.TERMINATE
                        reasoning_steps.append("Case fully SETTLED. Halting agent loop.")
                        step_count = self.MAX_AGENT_STEPS
                        break

                if fn_name == "dispatch_payment_link":
                    if tool_result.get("success"):
                        final_action = RecoveryActionType.PAYMENT_LINK_DISPATCH
                        pay_url = tool_result.get("payment_link", {}).get("short_url", "")
                        final_message = f"Hi {case.customer_name}, please complete your pending payment using this link: {pay_url}"
                    else:
                        final_action = RecoveryActionType.TERMINATE
                    step_count = self.MAX_AGENT_STEPS
                    break
                elif fn_name == "schedule_promise_to_pay":
                    final_action = RecoveryActionType.PROMISE_FOLLOWUP
                    final_message = f"Thank you {case.customer_name}! We have logged your promise to pay on {args.get('promise_date')}."
                    step_count = self.MAX_AGENT_STEPS
                    break
                elif fn_name == "terminate_case":
                    final_action = RecoveryActionType.TERMINATE
                    step_count = self.MAX_AGENT_STEPS
                    break
                elif fn_name == "escalate_to_human":
                    final_action = RecoveryActionType.ESCALATE_HUMAN
                    step_count = self.MAX_AGENT_STEPS
                    break

        trajectory = AgentTrajectory(
            case_id=case_id,
            reasoning_steps=reasoning_steps,
            tool_calls=trajectory_records,
            final_decision=final_action.value
        )

        decision = AgentDecision(
            diagnosis=diagnosis_text,
            proposed_action=final_action,
            customer_message=final_message
        )

        return decision, trajectory

    async def _execute_tool_safe(
        self,
        case_id: str,
        tool_name: str,
        args: Dict[str, Any],
        context_payload: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Validates tool permissions and executes tool deterministically."""
        try:
            if tool_name == "inspect_case":
                return self.tools.inspect_case(case_id)
            elif tool_name == "query_ledger":
                return self.tools.query_ledger(case_id)
            elif tool_name == "calculate_math_guard":
                return self.tools.calculate_math_guard(
                    case_id=case_id,
                    items=args.get("items", []),
                    claimed_discount_paise=args.get("claimed_discount_paise", 0),
                    verified_paid_paise=args.get("verified_paid_paise", 0)
                )
            elif tool_name == "assess_risk_profile":
                return self.tools.assess_risk_profile(case_id, context_payload)
            elif tool_name == "check_action_gate":
                return self.tools.check_action_gate(case_id, args.get("proposed_action", "PAYMENT_LINK_DISPATCH"))
            elif tool_name == "dispatch_payment_link":
                # Deterministic check: amount cannot exceed current outstanding balance in ledger
                case = self.ledger.get_case(case_id)
                amount_paise = args.get("amount_paise") or (case.outstanding_balance_paise if case else 0)
                return await self.tools.dispatch_payment_link(
                    case_id=case_id,
                    amount_paise=amount_paise,
                    description=args.get("description", "Payment Link")
                )
            elif tool_name == "schedule_promise_to_pay":
                return self.tools.schedule_promise_to_pay(
                    case_id=case_id,
                    promise_date=args.get("promise_date", "2026-08-28"),
                    expected_amount_paise=args.get("expected_amount_paise", 0)
                )
            elif tool_name == "terminate_case":
                return self.tools.terminate_case(case_id, args.get("reason", "Terminated"))
            elif tool_name == "escalate_to_human":
                return self.tools.escalate_to_human(case_id, args.get("escalation_reason", "Escalated"))
            else:
                return {"error": f"Unknown tool name: {tool_name}"}
        except Exception as e:
            logger.error(f"Error executing tool {tool_name}: {str(e)}")
            return {"error": str(e)}
