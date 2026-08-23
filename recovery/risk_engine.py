"""
Risk Intelligence & Scoring Engine for Razorpay Prysm.
Differentiates Prysm as a revenue-recovery intelligence system rather than a simple dunning bot.

For every case, Risk Engine calculates:
- churn_risk_score (0.0 to 1.0)
- default_risk_score (0.0 to 1.0)
- recommended_channel_and_tone
- max_recommended_discount_paise
- risk_reasons breakdown
"""

from typing import Dict, Any, List
from engine.schemas import RecoveryCase, RiskProfile, RiskChannelTone, CaseState


class RiskEngine:
    """
    Computes real-time risk scores and outreach strategy based on case attributes,
    unstructured communication triggers, and payment failure context.
    """

    def calculate_risk_profile(self, case: RecoveryCase, context_payload: Dict[str, Any] = None) -> RiskProfile:
        context_payload = context_payload or {}
        reasons: List[str] = []

        # 1. Base Default Risk Calculation
        default_risk = 0.2  # baseline 20%
        if case.attempt_count >= 2:
            default_risk += 0.3
            reasons.append(f"Multiple recovery attempts failed ({case.attempt_count} attempts)")
        
        if case.state == CaseState.OVERDUE:
            default_risk += 0.25
            reasons.append("Receivable status is OVERDUE")

        failure_reason = (context_payload.get("failure_reason") or "").lower()
        if "insufficient_funds" in failure_reason or "card_declined" in failure_reason:
            default_risk += 0.2
            reasons.append(f"Payment failure code: {failure_reason}")
        elif "network_error" in failure_reason or "gateway_timeout" in failure_reason:
            default_risk -= 0.1
            reasons.append("Technical gateway timeout detected (soft network failure)")

        # 2. Base Churn Risk Calculation
        churn_risk = 0.3  # baseline 30%
        if case.claimed_discount_paise > 0:
            churn_risk += 0.15
            reasons.append("Customer claimed promo/discount (price-sensitive)")

        customer_msg = context_payload.get("customer_message", "").lower()
        if any(w in customer_msg for w in ["cancel", "angry", "bad", "refund", "frustrated", "stop"]):
            churn_risk += 0.4
            reasons.append("Customer expressed dissatisfaction or intent to cancel")

        # Clamp scores between 0.0 and 1.0
        default_risk = round(min(1.0, max(0.0, default_risk)), 2)
        churn_risk = round(min(1.0, max(0.0, churn_risk)), 2)

        # 3. Dynamic Channel & Outreach Tone Recommendation
        if "network_error" in failure_reason or "gateway_timeout" in failure_reason:
            channel_tone = RiskChannelTone.SILENT_RETRY_ONLY
        elif churn_risk >= 0.6:
            channel_tone = RiskChannelTone.WHATSAPP_SOFT_HELPFUL
        elif default_risk >= 0.7 and case.expected_amount_paise >= 500000: # >= ₹5000
            channel_tone = RiskChannelTone.HUMAN_PHONE_ESCALATION
        elif default_risk >= 0.6:
            channel_tone = RiskChannelTone.WHATSAPP_URGENT_DIRECT
        else:
            channel_tone = RiskChannelTone.WHATSAPP_SOFT_HELPFUL

        # 4. Maximum Goodwill Discount Limit (Max 10% of total, capped at ₹500 / 50000 paise)
        max_discount_paise = min(50000, int(case.expected_amount_paise * 0.10))

        return RiskProfile(
            churn_risk_score=churn_risk,
            default_risk_score=default_risk,
            recommended_channel_and_tone=channel_tone,
            max_recommended_discount_paise=max_discount_paise,
            risk_reasons=reasons
        )
