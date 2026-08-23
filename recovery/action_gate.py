"""
Action Safety Gate for Razorpay Prysm.
INVARIANT 3: No recovery action can execute if the case is SETTLED, DISPUTED,
USER_DECLINED / TERMINATED_BY_USER, on ACTIVE_COOLDOWN, or EXHAUSTED (max 3 attempts).
INVARIANT 4: Enforces DB-level idempotency lock for (case_id, attempt_number, action_type).
"""

from typing import Optional
from datetime import datetime
from engine.schemas import RecoveryCase, RecoveryActionType, CaseState, GateResult
from engine.ledger import Ledger
from recovery.policy import RecoveryPolicy


class ActionGate:
    """
    Deterministic Action Safety Gate.
    The LLM proposes interventions; Action Gate validates against hard compliance,
    state invariants, and database idempotency locks before allowing execution.
    """

    @classmethod
    def validate_and_authorize(
        cls,
        case: RecoveryCase,
        proposed_action: RecoveryActionType,
        ledger: Optional[Ledger] = None,
        override_now: Optional[datetime] = None
    ) -> GateResult:
        now = override_now or datetime.utcnow()

        # Rule 1: Settled Case Check
        if case.state == CaseState.SETTLED:
            return GateResult(
                approved=False,
                reason="Denied: Case is already fully SETTLED. Zero recovery actions permitted.",
                code="ERR_STATE_SETTLED",
                case_id=case.id,
                proposed_action=proposed_action
            )

        # Rule 2: Compliance Opt-Out & Recovery Frozen (Disputed / Terminated) Check
        if case.state == CaseState.TERMINATED_BY_USER:
            return GateResult(
                approved=False,
                reason="Denied: Case was TERMINATED_BY_USER (Compliance Opt-Out). Interventions halted.",
                code="ERR_USER_TERMINATED",
                case_id=case.id,
                proposed_action=proposed_action
            )

        if case.state == CaseState.DISPUTED:
            return GateResult(
                approved=False,
                reason="Denied: Case is DISPUTED. Automated recovery interventions frozen until dispute resolution.",
                code="ERR_STATE_DISPUTED",
                case_id=case.id,
                proposed_action=proposed_action
            )

        # Rule 3: Max Attempts Exhausted Check
        if case.attempt_count >= RecoveryPolicy.MAX_ATTEMPTS and proposed_action not in [
            RecoveryActionType.TERMINATE, RecoveryActionType.ESCALATE_HUMAN
        ]:
            return GateResult(
                approved=False,
                reason=f"Denied: Maximum recovery attempts ({RecoveryPolicy.MAX_ATTEMPTS}) reached. Escalating case.",
                code="ERR_MAX_ATTEMPTS_EXHAUSTED",
                case_id=case.id,
                proposed_action=proposed_action
            )

        # Rule 4: Active Cooldown Check
        if RecoveryPolicy.is_in_cooldown(case, now) and proposed_action not in [
            RecoveryActionType.TERMINATE, RecoveryActionType.ESCALATE_HUMAN
        ]:
            return GateResult(
                approved=False,
                reason="Denied: Case is currently under active COOLDOWN period. Contact muted.",
                code="ERR_ACTIVE_COOLDOWN",
                case_id=case.id,
                proposed_action=proposed_action
            )

        # Rule 5: Zero Outstanding Balance Check
        if case.outstanding_balance_paise <= 0 and proposed_action not in [
            RecoveryActionType.TERMINATE, RecoveryActionType.ESCALATE_HUMAN
        ]:
            return GateResult(
                approved=False,
                reason="Denied: Outstanding balance is 0 paise. No payment owed.",
                code="ERR_ZERO_BALANCE",
                case_id=case.id,
                proposed_action=proposed_action
            )

        # Rule 6: DB-level Idempotency Mutex Lock Check (if ledger provided)
        if ledger is not None and proposed_action not in [RecoveryActionType.TERMINATE, RecoveryActionType.ESCALATE_HUMAN]:
            attempt_num = case.attempt_count + 1
            acquired = ledger.register_idempotency_lock(case.id, attempt_num, proposed_action.value)
            if not acquired:
                return GateResult(
                    approved=False,
                    reason=f"Denied: Idempotency violation! Action '{proposed_action.value}' for attempt #{attempt_num} already executing or executed.",
                    code="ERR_IDEMPOTENCY_LOCK_FAILED",
                    case_id=case.id,
                    proposed_action=proposed_action
                )

        return GateResult(
            approved=True,
            reason="Approved: All safety gate rules and idempotency checks passed.",
            code="SUCCESS_GATE_APPROVED",
            case_id=case.id,
            proposed_action=proposed_action
        )
