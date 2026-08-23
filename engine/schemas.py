"""
Pydantic v2 Models and Enums for Razorpay Prysm.
INVARIANT: Currency values are strictly represented as 64-bit integer paise (₹1 = 100 paise).
Floating-point arithmetic for currency is forbidden across all schemas and operations.
"""

from enum import Enum
from typing import List, Optional, Dict, Any
from datetime import datetime
from pydantic import BaseModel, Field, field_validator


class CaseState(str, Enum):
    OPEN = "OPEN"
    PARTIAL = "PARTIAL"
    OVERDUE = "OVERDUE"
    PROMISED_TO_PAY = "PROMISED_TO_PAY"
    DISPUTED = "DISPUTED"                 # Recovery-terminal (frozen), NOT case-terminal
    SETTLED = "SETTLED"                   # Hard Case-terminal
    TERMINATED_BY_USER = "TERMINATED_BY_USER"  # Hard Case-terminal
    ESCALATED_MAX_ATTEMPTS = "ESCALATED_MAX_ATTEMPTS"  # Hard Case-terminal


class RecoveryActionType(str, Enum):
    SILENT_RETRY = "SILENT_RETRY"
    FRIENDLY_NUDGE = "FRIENDLY_NUDGE"
    PAYMENT_LINK_DISPATCH = "PAYMENT_LINK_DISPATCH"
    PROMISE_FOLLOWUP = "PROMISE_FOLLOWUP"
    TERMINATE = "TERMINATE"
    ESCALATE_HUMAN = "ESCALATE_HUMAN"


class RiskChannelTone(str, Enum):
    WHATSAPP_SOFT_HELPFUL = "WHATSAPP_SOFT_HELPFUL"
    WHATSAPP_URGENT_DIRECT = "WHATSAPP_URGENT_DIRECT"
    EMAIL_FORMAL_NOTICE = "EMAIL_FORMAL_NOTICE"
    SILENT_RETRY_ONLY = "SILENT_RETRY_ONLY"
    HUMAN_PHONE_ESCALATION = "HUMAN_PHONE_ESCALATION"


class OrderItem(BaseModel):
    name: str = Field(..., description="Item name or description")
    unit_price_paise: int = Field(..., ge=0, description="Unit price in integer paise")
    quantity: int = Field(..., gt=0, description="Item quantity")

    @property
    def total_item_paise(self) -> int:
        return self.unit_price_paise * self.quantity


class ExtractionResult(BaseModel):
    items: List[OrderItem] = Field(default_factory=list, description="Extracted order items")
    claimed_discount_paise: int = Field(default=0, ge=0, description="Claimed discount in paise")
    claimed_paid_paise: int = Field(default=0, ge=0, description="Claimed amount already paid in paise")
    customer_intent: str = Field(..., description="Summary of customer intent or message")
    promised_date: Optional[str] = Field(default=None, description="ISO format date string for promise to pay")
    is_dispute: bool = Field(default=False, description="Whether customer is disputing charge or goods")
    is_optout: bool = Field(default=False, description="Whether customer requested opt-out / termination")


class RiskProfile(BaseModel):
    churn_risk_score: float = Field(..., ge=0.0, le=1.0, description="Probability of customer churn if hard-nudged")
    default_risk_score: float = Field(..., ge=0.0, le=1.0, description="Probability of non-payment / default")
    recommended_channel_and_tone: RiskChannelTone = Field(..., description="Recommended outreach tone/channel")
    max_recommended_discount_paise: int = Field(default=0, ge=0, description="Max dynamic goodwill discount allowed in paise")
    risk_reasons: List[str] = Field(default_factory=list, description="List of risk indicators")


class ToolCallRecord(BaseModel):
    tool_name: str
    args: Dict[str, Any]
    result: Dict[str, Any]
    timestamp: str


class AgentTrajectory(BaseModel):
    case_id: str
    reasoning_steps: List[str] = Field(default_factory=list)
    tool_calls: List[ToolCallRecord] = Field(default_factory=list)
    final_decision: str
    confidence_score: float = Field(default=1.0, ge=0.0, le=1.0)


class AgentDecision(BaseModel):
    diagnosis: str
    proposed_action: RecoveryActionType
    scheduled_for: Optional[datetime] = None
    customer_message: Optional[str] = None
    discount_offered_paise: int = 0
    confidence_score: float = 1.0


class RecoveryCase(BaseModel):
    id: str
    merchant_id: str = "merchant_prysm_01"
    order_id: str
    customer_name: str = "Customer"
    customer_phone: str = "+919999999999"
    customer_email: str = "customer@example.com"
    state: CaseState = CaseState.OPEN
    items: List[OrderItem] = Field(default_factory=list)
    claimed_discount_paise: int = 0
    expected_amount_paise: int = 0
    verified_paid_paise: int = 0
    outstanding_balance_paise: int = 0
    attempt_count: int = 0
    last_attempt_at: Optional[datetime] = None
    cooldown_until: Optional[datetime] = None
    promise_date: Optional[str] = None
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)

    @field_validator('expected_amount_paise', 'verified_paid_paise', 'outstanding_balance_paise', mode='before')
    def validate_integer_paise(cls, v):
        if isinstance(v, float):
            raise ValueError(f"Floating point monetary value prohibited: {v}. Use integer paise.")
        return int(v)


class Event(BaseModel):
    event_id: str
    case_id: str
    event_type: str
    payload: Dict[str, Any] = Field(default_factory=dict)
    timestamp: datetime = Field(default_factory=datetime.utcnow)


class GateResult(BaseModel):
    approved: bool
    reason: str
    code: str
    case_id: str
    proposed_action: RecoveryActionType
