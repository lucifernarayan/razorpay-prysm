"""
Monotonic State Machine Graph for Razorpay Prysm.
Enforces non-revertible state transition rules.

CRITICAL DISPUTE SEMANTICS:
- DISPUTED is recovery-terminal: automated recovery interventions are frozen while disputed.
  However, DISPUTED is NOT case-terminal: a dispute can be resolved, transitioning back to OPEN, PARTIAL, or SETTLED.
- Hard Case-Terminal States: SETTLED, TERMINATED_BY_USER, ESCALATED_MAX_ATTEMPTS.
  Once a case reaches a hard terminal state, no further transitions to active recovery states are allowed.
"""

from typing import Set, Dict
from engine.schemas import CaseState


class InvalidStateTransitionError(Exception):
    """Raised when an illegal state transition is attempted."""
    pass


# Define hard case-terminal states
HARD_TERMINAL_STATES: Set[CaseState] = {
    CaseState.SETTLED,
    CaseState.TERMINATED_BY_USER,
    CaseState.ESCALATED_MAX_ATTEMPTS,
}

# Define recovery-frozen states (automated recovery halted, but state can be un-frozen by human/resolution)
RECOVERY_FROZEN_STATES: Set[CaseState] = {
    CaseState.DISPUTED,
}


# Valid transition graph: current_state -> set of valid target states
VALID_TRANSITIONS: Dict[CaseState, Set[CaseState]] = {
    CaseState.OPEN: {
        CaseState.OPEN,
        CaseState.PARTIAL,
        CaseState.OVERDUE,
        CaseState.PROMISED_TO_PAY,
        CaseState.DISPUTED,
        CaseState.SETTLED,
        CaseState.TERMINATED_BY_USER,
        CaseState.ESCALATED_MAX_ATTEMPTS,
    },
    CaseState.PARTIAL: {
        CaseState.PARTIAL,
        CaseState.OVERDUE,
        CaseState.PROMISED_TO_PAY,
        CaseState.DISPUTED,
        CaseState.SETTLED,
        CaseState.TERMINATED_BY_USER,
        CaseState.ESCALATED_MAX_ATTEMPTS,
    },
    CaseState.OVERDUE: {
        CaseState.OVERDUE,
        CaseState.PARTIAL,
        CaseState.PROMISED_TO_PAY,
        CaseState.DISPUTED,
        CaseState.SETTLED,
        CaseState.TERMINATED_BY_USER,
        CaseState.ESCALATED_MAX_ATTEMPTS,
    },
    CaseState.PROMISED_TO_PAY: {
        CaseState.PROMISED_TO_PAY,
        CaseState.PARTIAL,
        CaseState.OVERDUE,
        CaseState.DISPUTED,
        CaseState.SETTLED,
        CaseState.TERMINATED_BY_USER,
        CaseState.ESCALATED_MAX_ATTEMPTS,
    },
    # DISPUTED can transition to SETTLED (if dispute resolved with payment), OPEN/PARTIAL (if dispute resolved), or TERMINATED (if refunded)
    CaseState.DISPUTED: {
        CaseState.DISPUTED,
        CaseState.OPEN,
        CaseState.PARTIAL,
        CaseState.SETTLED,
        CaseState.TERMINATED_BY_USER,
    },
    # Hard terminal states cannot transition anywhere (except self)
    CaseState.SETTLED: {CaseState.SETTLED},
    CaseState.TERMINATED_BY_USER: {CaseState.TERMINATED_BY_USER},
    CaseState.ESCALATED_MAX_ATTEMPTS: {CaseState.ESCALATED_MAX_ATTEMPTS},
}


def is_hard_terminal(state: CaseState) -> bool:
    """Returns True if state is permanently terminal."""
    return state in HARD_TERMINAL_STATES


def is_recovery_frozen(state: CaseState) -> bool:
    """Returns True if state freezes recovery actions (DISPUTED or HARD_TERMINAL)."""
    return state in RECOVERY_FROZEN_STATES or state in HARD_TERMINAL_STATES


def validate_state_transition(current_state: CaseState, new_state: CaseState) -> None:
    """
    Validates whether transitioning from current_state to new_state is permissible.
    Raises InvalidStateTransitionError if transition is forbidden.
    """
    if current_state == new_state:
        return

    if is_hard_terminal(current_state):
        raise InvalidStateTransitionError(
            f"Cannot transition case out of hard terminal state '{current_state.value}' to '{new_state.value}'."
        )

    allowed = VALID_TRANSITIONS.get(current_state, set())
    if new_state not in allowed:
        raise InvalidStateTransitionError(
            f"Invalid state transition from '{current_state.value}' to '{new_state.value}'."
        )
