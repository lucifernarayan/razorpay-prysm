"""
Regression Test Suite for Dashboard & Demo Case Creation.
Verifies that raw dictionary items passed into create_case and calculate_and_verify_balance
are cleanly normalized into strongly-typed OrderItem Pydantic models at the application boundary
without raising AttributeError: 'dict' object has no attribute 'unit_price_paise'.
"""

import unittest
import os
from engine.schemas import OrderItem, CaseState
from engine.math_guard import calculate_and_verify_balance, MathValidationError
from engine.ledger import Ledger


class TestDashboardRegression(unittest.TestCase):
    def setUp(self):
        self.db_path = f"test_reg_{os.getpid()}_{id(self)}.db"
        self.ledger = Ledger(self.db_path)

    def tearDown(self):
        try:
            if os.path.exists(self.db_path):
                os.remove(self.db_path)
        except Exception:
            pass

    def test_dashboard_dict_item_creation_regression(self):
        """Dashboard creates case with raw dict items; must normalize to OrderItem models."""
        raw_items = [
            {"name": "Designer Denim Shirt", "unit_price_paise": 60000, "quantity": 2}
        ]

        # Should NOT raise AttributeError: 'dict' object has no attribute 'unit_price_paise'
        case = self.ledger.create_case(
            case_id="c_reg_dash_01",
            order_id="ord_reg_01",
            items=raw_items,
            customer_name="Dashboard User"
        )

        self.assertEqual(case.expected_amount_paise, 120000)
        self.assertEqual(case.outstanding_balance_paise, 120000)
        self.setIsInstance(case.items[0], OrderItem)

    def test_math_guard_dict_normalization_regression(self):
        """Math Guard receives dict items at boundary; must normalize safely."""
        raw_items = [
            {"name": "Fashion Jacket", "unit_price_paise": 150000, "quantity": 1}
        ]

        exp, out = calculate_and_verify_balance(raw_items, claimed_discount_paise=20000, verified_paid_paise=0)
        self.assertEqual(exp, 130000)
        self.assertEqual(out, 130000)

    def setIsInstance(self, obj, cls):
        self.assertTrue(isinstance(obj, cls), f"Object {obj} is not instance of {cls}")


if __name__ == "__main__":
    unittest.main()
