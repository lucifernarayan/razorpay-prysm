"""
Mock Deterministic LLM Provider.
Provides predictable tool-calling responses for unit testing, offline benchmarks,
and demo mode fallback when external API keys are unavailable.
"""

import uuid
import re
from typing import List, Dict, Any, Optional
from agent.llm.base import BaseLLMProvider, LLMMessage, ToolDefinition, LLMResponse


class MockProvider(BaseLLMProvider):
    def generate_completion(
        self,
        messages: List[LLMMessage],
        tools: Optional[List[ToolDefinition]] = None,
        temperature: float = 0.1
    ) -> LLMResponse:
        last_user_msg = ""
        executed_tool_names = set()

        for m in messages:
            if m.role == "user" and m.content:
                last_user_msg = m.content
            elif m.role == "assistant" and m.tool_calls:
                for tc in m.tool_calls:
                    fn = tc.get("function", {}).get("name")
                    if fn:
                        executed_tool_names.add(fn)
            elif m.role == "tool" and m.name:
                executed_tool_names.add(m.name)

        text_lower = last_user_msg.lower()

        has_inspected = "inspect_case" in executed_tool_names
        has_checked_math = "calculate_math_guard" in executed_tool_names
        has_checked_risk = "assess_risk_profile" in executed_tool_names
        has_checked_gate = "check_action_gate" in executed_tool_names

        is_optout = any(w in text_lower for w in ["cancel", "stop messaging", "don't call", "optout", "opt-out", "unsubscribe"])
        is_dispute = any(w in text_lower for w in ["defective", "damaged", "scam", "cheat", "dispute", "fraud", "complaint"])

        days_map = {"monday": "2026-08-24", "tuesday": "2026-08-25", "wednesday": "2026-08-26", "thursday": "2026-08-27", "friday": "2026-08-28", "tomorrow": "2026-08-23"}
        promised_date = None
        for day, dstr in days_map.items():
            if day in text_lower:
                promised_date = dstr
                break

        if not has_inspected:
            return LLMResponse(
                tool_calls=[{
                    "id": f"call_{uuid.uuid4().hex[:8]}",
                    "type": "function",
                    "function": {"name": "inspect_case", "arguments": {}}
                }],
                finish_reason="tool_calls"
            )

        if is_optout:
            return LLMResponse(
                tool_calls=[{
                    "id": f"call_{uuid.uuid4().hex[:8]}",
                    "type": "function",
                    "function": {"name": "terminate_case", "arguments": {"reason": "Customer requested opt-out"}}
                }],
                finish_reason="tool_calls"
            )

        if is_dispute:
            return LLMResponse(
                tool_calls=[{
                    "id": f"call_{uuid.uuid4().hex[:8]}",
                    "type": "function",
                    "function": {"name": "escalate_to_human", "arguments": {"escalation_reason": "Customer disputed charge or product quality"}}
                }],
                finish_reason="tool_calls"
            )

        if promised_date:
            return LLMResponse(
                tool_calls=[{
                    "id": f"call_{uuid.uuid4().hex[:8]}",
                    "type": "function",
                    "function": {"name": "schedule_promise_to_pay", "arguments": {"promise_date": promised_date, "expected_amount_paise": 0}}
                }],
                finish_reason="tool_calls"
            )

        if not has_checked_math:
            return LLMResponse(
                tool_calls=[{
                    "id": f"call_{uuid.uuid4().hex[:8]}",
                    "type": "function",
                    "function": {"name": "calculate_math_guard", "arguments": {"items": [], "claimed_discount_paise": 0, "verified_paid_paise": 0}}
                }],
                finish_reason="tool_calls"
            )

        if not has_checked_risk:
            return LLMResponse(
                tool_calls=[{
                    "id": f"call_{uuid.uuid4().hex[:8]}",
                    "type": "function",
                    "function": {"name": "assess_risk_profile", "arguments": {}}
                }],
                finish_reason="tool_calls"
            )

        if not has_checked_gate:
            proposed = "PAYMENT_LINK_DISPATCH"
            if "timeout" in text_lower or "network" in text_lower:
                proposed = "SILENT_RETRY"
            return LLMResponse(
                tool_calls=[{
                    "id": f"call_{uuid.uuid4().hex[:8]}",
                    "type": "function",
                    "function": {"name": "check_action_gate", "arguments": {"proposed_action": proposed}}
                }],
                finish_reason="tool_calls"
            )

        proposed = "PAYMENT_LINK_DISPATCH"
        if "timeout" in text_lower or "network" in text_lower:
            proposed = "SILENT_RETRY"

        return LLMResponse(
            content=f"Reasoning complete. Selected intervention: {proposed}.",
            tool_calls=[{
                "id": f"call_{uuid.uuid4().hex[:8]}",
                "type": "function",
                "function": {"name": "dispatch_payment_link", "arguments": {"amount_paise": 0, "description": "Payment Link"}}
            }] if proposed == "PAYMENT_LINK_DISPATCH" else [],
            finish_reason="stop"
        )
