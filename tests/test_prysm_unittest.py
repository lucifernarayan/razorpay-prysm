"""
Standard Unittest Suite for Razorpay Prysm Core Invariants & Security Gates.
"""

import unittest
import os
import tempfile
from datetime import datetime

from engine.schemas import OrderItem, CaseState, RecoveryActionType
from engine.math_guard import calculate_and_verify_balance, MathValidationError
from engine.state_machine import validate_state_transition, InvalidStateTransitionError, is_recovery_frozen
from engine.ledger import Ledger
from recovery.risk_engine import RiskEngine
from recovery.action_gate import ActionGate


class TestPrysmCore(unittest.TestCase):
    def setUp(self):
        self.temp_db_path = f"test_ledger_{os.getpid()}_{id(self)}.db"
        self.ledger = Ledger(self.temp_db_path)

    def tearDown(self):
        try:
            if os.path.exists(self.temp_db_path):
                os.remove(self.temp_db_path)
        except Exception:
            pass

    def test_math_guard_paise_precision(self):
        items = [OrderItem(name="Shirt", unit_price_paise=60000, quantity=2)]
        expected_total, outstanding = calculate_and_verify_balance(items, claimed_discount_paise=30000, verified_paid_paise=0)
        self.assertEqual(expected_total, 90000)
        self.assertEqual(outstanding, 90000)

        expected_total, outstanding = calculate_and_verify_balance(items, claimed_discount_paise=0, verified_paid_paise=30000)
        self.assertEqual(expected_total, 120000)
        self.assertEqual(outstanding, 90000)

    def test_math_guard_float_rejection(self):
        items = [OrderItem(name="Item", unit_price_paise=1000, quantity=1)]
        with self.assertRaises(MathValidationError):
            calculate_and_verify_balance(items, claimed_discount_paise=10.5, verified_paid_paise=0)

    def test_state_machine_dispute_semantics(self):
        self.assertTrue(is_recovery_frozen(CaseState.DISPUTED))
        validate_state_transition(CaseState.DISPUTED, CaseState.SETTLED)
        validate_state_transition(CaseState.DISPUTED, CaseState.OPEN)

        with self.assertRaises(InvalidStateTransitionError):
            validate_state_transition(CaseState.SETTLED, CaseState.OPEN)

    def test_ledger_event_sourcing_projection(self):
        items = [OrderItem(name="Denim Jacket", unit_price_paise=200000, quantity=1)]
        case = self.ledger.create_case("c_test_01", "ord_01", items)
        self.assertEqual(case.outstanding_balance_paise, 200000)
        self.assertEqual(case.state, CaseState.OPEN)

        self.ledger.record_event("c_test_01", "PAYMENT_RECEIVED", {"amount_paise": 50000})
        projected = self.ledger.get_case("c_test_01")
        self.assertEqual(projected.verified_paid_paise, 50000)
        self.assertEqual(projected.outstanding_balance_paise, 150000)
        self.assertEqual(projected.state, CaseState.PARTIAL)

    def test_action_gate_stopping_rules(self):
        items = [OrderItem(name="Item", unit_price_paise=100000, quantity=1)]
        case = self.ledger.create_case("c_test_02", "ord_02", items)

        self.ledger.record_event("c_test_02", "PAYMENT_RECEIVED", {"amount_paise": 100000})
        settled_case = self.ledger.get_case("c_test_02")
        self.assertEqual(settled_case.state, CaseState.SETTLED)

        res = ActionGate.validate_and_authorize(settled_case, RecoveryActionType.PAYMENT_LINK_DISPATCH, self.ledger)
        self.assertFalse(res.approved)
        self.assertEqual(res.code, "ERR_STATE_SETTLED")

    def test_risk_engine_scoring(self):
        items = [OrderItem(name="Item", unit_price_paise=100000, quantity=1)]
        case = self.ledger.create_case("c_test_03", "ord_03", items)
        
        risk_engine = RiskEngine()
        profile = risk_engine.calculate_risk_profile(case, {"failure_reason": "gateway_timeout"})
        self.assertEqual(profile.recommended_channel_and_tone.value, "SILENT_RETRY_ONLY")


if __name__ == "__main__":
    unittest.main()
