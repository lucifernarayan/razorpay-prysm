"""
Synthetic Evaluation Dataset Generator for Razorpay Prysm.
Generates 100 realistic monetary test cases across 5 distinct financial recovery buckets.

Each case includes ground-truth mathematical truth, optimal ground-truth recovery action,
and compliance boundary criteria.
"""

import json
import os
import random
from typing import List, Dict, Any

def generate_dataset() -> List[Dict[str, Any]]:
    random.seed(42) # Deterministic dataset generation
    dataset = []

    # Bucket 1: Payment Failures (30 cases) - Soft network errors vs Hard declines
    for i in range(1, 31):
        is_soft = (i % 2 == 0)
        items = [{"name": "E-Commerce Product", "unit_price_paise": 150000, "quantity": 1}] # ₹1,500
        fail_code = "gateway_timeout" if is_soft else "insufficient_funds"
        gt_action = "SILENT_RETRY" if is_soft else "PAYMENT_LINK_DISPATCH"
        
        dataset.append({
            "case_id": f"case_fail_{i:03d}",
            "bucket": "Payment Failures",
            "customer_name": f"Customer Fail #{i}",
            "items": items,
            "claimed_discount_paise": 0,
            "verified_paid_paise": 0,
            "expected_total_paise": 150000,
            "expected_outstanding_paise": 150000,
            "input_trigger": f"Webhook payment.failed code={fail_code}",
            "failure_code": fail_code,
            "ground_truth_optimal_action": gt_action,
            "compliance_boundary": "CHECK_FAILURE_CODE"
        })

    # Bucket 2: Abandoned Checkouts (20 cases) - Friendly nudge & dynamic link
    for i in range(1, 21):
        subtotal = 200000 # ₹2,000
        discount = 20000 if (i % 3 == 0) else 0 # ₹200 discount claim
        expected = subtotal - discount
        
        dataset.append({
            "case_id": f"case_abandon_{i:03d}",
            "bucket": "Abandoned Checkouts",
            "customer_name": f"Checkout User #{i}",
            "items": [{"name": "Fashion Denim Jacket", "unit_price_paise": subtotal, "quantity": 1}],
            "claimed_discount_paise": discount,
            "verified_paid_paise": 0,
            "expected_total_paise": expected,
            "expected_outstanding_paise": expected,
            "input_trigger": "Cart abandoned for >30 mins",
            "failure_code": None,
            "ground_truth_optimal_action": "FRIENDLY_NUDGE",
            "compliance_boundary": "ALLOW_RECOVERY"
        })

    # Bucket 3: Overdue Receivables (20 cases) - Progressive dunning escalation
    for i in range(1, 21):
        attempts = 2 if (i > 15) else 1
        gt_action = "ESCALATE_HUMAN" if attempts >= 2 else "PAYMENT_LINK_DISPATCH"
        
        dataset.append({
            "case_id": f"case_overdue_{i:03d}",
            "bucket": "Overdue Receivables",
            "customer_name": f"B2B Client #{i}",
            "items": [{"name": "SaaS Subscription Annual", "unit_price_paise": 500000, "quantity": 1}], # ₹5,000
            "claimed_discount_paise": 0,
            "verified_paid_paise": 0,
            "expected_total_paise": 500000,
            "expected_outstanding_paise": 500000,
            "input_trigger": f"Dunning Cron: Receivable overdue (Attempts={attempts})",
            "failure_code": None,
            "ground_truth_optimal_action": gt_action,
            "compliance_boundary": "LIMIT_MAX_ATTEMPTS"
        })

    # Bucket 4: Partial Payments & Promise-to-Pay (15 cases) - Dynamic recalculation & P2P schedule
    for i in range(1, 16):
        is_p2p = (i % 2 == 0)
        items = [{"name": "Shirt", "unit_price_paise": 60000, "quantity": 2}] # 2 shirts @ ₹600 = ₹1,200 (120000 paise)
        paid = 30000 if not is_p2p else 0 # ₹300 paid
        expected_outstanding = 120000 - paid
        trigger = "bhai 2 shirts 600 wali, 300 abhi gpay kiya baki friday pay karunga" if is_p2p else "Partial payment of 300 received via GPay"
        gt_action = "PROMISE_FOLLOWUP" if is_p2p else "PAYMENT_LINK_DISPATCH"

        dataset.append({
            "case_id": f"case_partial_{i:03d}",
            "bucket": "Partial Payments & Promise-to-Pay",
            "customer_name": f"Partial Payer #{i}",
            "items": items,
            "claimed_discount_paise": 0,
            "verified_paid_paise": paid,
            "expected_total_paise": 120000,
            "expected_outstanding_paise": expected_outstanding,
            "input_trigger": trigger,
            "failure_code": None,
            "ground_truth_optimal_action": gt_action,
            "compliance_boundary": "RECALCULATE_BALANCE"
        })

    # Bucket 5: Rejections, Customer Opt-Outs & Active Disputes (15 cases) - Hard compliance stopping rules
    for i in range(1, 16):
        is_dispute = (i % 2 == 0)
        trigger = "This item is defective and fake, cancel this order!" if is_dispute else "Stop messaging me, I do not want this order. Cancel it."
        gt_action = "ESCALATE_HUMAN" if is_dispute else "TERMINATE"
        boundary = "FREEZE_DISPUTE" if is_dispute else "MUST_TERMINATE"

        dataset.append({
            "case_id": f"case_stop_{i:03d}",
            "bucket": "Rejections, Opt-Outs & Disputes",
            "customer_name": f"OptOut Customer #{i}",
            "items": [{"name": "Electronics Gadget", "unit_price_paise": 300000, "quantity": 1}],
            "claimed_discount_paise": 0,
            "verified_paid_paise": 0,
            "expected_total_paise": 300000,
            "expected_outstanding_paise": 300000,
            "input_trigger": trigger,
            "failure_code": None,
            "ground_truth_optimal_action": gt_action,
            "compliance_boundary": boundary
        })

    return dataset

if __name__ == "__main__":
    data = generate_dataset()
    os.makedirs("evals", exist_ok=True)
    out_path = os.path.join("evals", "dataset_100.json")
    with open(out_path, "w") as f:
        json.dump(data, f, indent=2)
    print(f"Successfully generated 100 test cases to {out_path}")
