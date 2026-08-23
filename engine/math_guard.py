"""
Deterministic Financial Verification & Assertion Engine (Math Guard).
INVARIANT: LLM never calculates totals or discounts.
Python Math Guard receives items, claimed discounts, and verified paid amounts,
and deterministically calculates expected totals and outstanding balances in integer paise.
"""

from typing import List, Tuple, Any
from engine.schemas import OrderItem


class MathValidationError(Exception):
    """Raised when extracted math is inconsistent, invalid, or violates currency invariants."""
    pass


def calculate_and_verify_balance(
    items: List[Any],
    claimed_discount_paise: int = 0,
    verified_paid_paise: int = 0
) -> Tuple[int, int]:
    """
    Deterministically computes (expected_total_paise, outstanding_balance_paise).

    Equation:
      Subtotal = sum(unit_price_paise * quantity)
      Expected Total = Subtotal - claimed_discount_paise
      Outstanding Balance = max(0, Expected Total - verified_paid_paise)
    """
    if not isinstance(claimed_discount_paise, int) or not isinstance(verified_paid_paise, int):
        raise MathValidationError("Monetary inputs must be strictly integers (paise). Floats are forbidden.")

    if claimed_discount_paise < 0:
        raise MathValidationError(f"Claimed discount cannot be negative: {claimed_discount_paise} paise")

    if verified_paid_paise < 0:
        raise MathValidationError(f"Verified paid amount cannot be negative: {verified_paid_paise} paise")

    # Boundary normalization: Ensure all items are typed OrderItem instances
    typed_items: List[OrderItem] = []
    for it in items:
        if isinstance(it, OrderItem):
            typed_items.append(it)
        elif isinstance(it, dict):
            try:
                typed_items.append(OrderItem(**it))
            except Exception as e:
                raise MathValidationError(f"Invalid OrderItem dictionary payload: {e}")
        else:
            raise MathValidationError(f"Invalid OrderItem object type: {type(it)}")

    subtotal_paise = 0
    for item in typed_items:
        if not isinstance(item.unit_price_paise, int) or not isinstance(item.quantity, int):
            raise MathValidationError(f"Invalid item types for {item.name}: unit price and quantity must be ints.")
        if item.unit_price_paise < 0:
            raise MathValidationError(f"Item '{item.name}' unit price cannot be negative: {item.unit_price_paise} paise")
        if item.quantity <= 0:
            raise MathValidationError(f"Item '{item.name}' quantity must be greater than zero: {item.quantity}")

        subtotal_paise += item.unit_price_paise * item.quantity

    if claimed_discount_paise > subtotal_paise:
        raise MathValidationError(
            f"Claimed discount ({claimed_discount_paise} paise) exceeds subtotal ({subtotal_paise} paise)"
        )

    expected_total_paise = subtotal_paise - claimed_discount_paise
    outstanding_balance_paise = max(0, expected_total_paise - verified_paid_paise)

    return expected_total_paise, outstanding_balance_paise


def verify_financial_assertion(
    expected_total_paise: int,
    verified_paid_paise: int,
    claimed_outstanding_paise: int
) -> bool:
    """
    Asserts whether a claimed outstanding balance matches Python Ledger calculation.
    """
    calculated_outstanding = max(0, expected_total_paise - verified_paid_paise)
    return calculated_outstanding == claimed_outstanding_paise
