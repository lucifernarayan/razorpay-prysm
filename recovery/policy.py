"""
Progressive Dunning Policy & Recovery Matrix for Razorpay Prysm.
Defines automated retry delays, promise follow-up schedules, and cooldown thresholds.
"""

from datetime import datetime, timedelta
from typing import Optional
from engine.schemas import RecoveryCase, RecoveryActionType, CaseState


class RecoveryPolicy:
    COOLDOWN_HOURS: int = 2
    MAX_ATTEMPTS: int = 3

    @classmethod
    def get_cooldown_expiry(cls, from_time: Optional[datetime] = None) -> datetime:
        from_time = from_time or datetime.utcnow()
        return from_time + timedelta(hours=cls.COOLDOWN_HOURS)

    @classmethod
    def is_in_cooldown(cls, case: RecoveryCase, current_time: Optional[datetime] = None) -> bool:
        current_time = current_time or datetime.utcnow()
        if case.cooldown_until and current_time < case.cooldown_until:
            return True
        if case.last_attempt_at:
            time_since_last = current_time - case.last_attempt_at
            if time_since_last < timedelta(hours=cls.COOLDOWN_HOURS):
                return True
        return False

    @classmethod
    def recommend_action_type(
        cls,
        case: RecoveryCase,
        failure_code: Optional[str] = None,
        is_p2p: bool = False,
        is_dispute: bool = False,
        is_optout: bool = False
    ) -> RecoveryActionType:
        if is_optout:
            return RecoveryActionType.TERMINATE
        if is_dispute or case.state == CaseState.DISPUTED:
            return RecoveryActionType.ESCALATE_HUMAN
        if case.attempt_count >= cls.MAX_ATTEMPTS:
            return RecoveryActionType.ESCALATE_HUMAN
        if is_p2p:
            return RecoveryActionType.PROMISE_FOLLOWUP

        if failure_code and ("network" in failure_code.lower() or "timeout" in failure_code.lower()):
            return RecoveryActionType.SILENT_RETRY

        if case.attempt_count == 0:
            return RecoveryActionType.FRIENDLY_NUDGE
        elif case.attempt_count == 1:
            return RecoveryActionType.PAYMENT_LINK_DISPATCH
        else:
            return RecoveryActionType.PAYMENT_LINK_DISPATCH
