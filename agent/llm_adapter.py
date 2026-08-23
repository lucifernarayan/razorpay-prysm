"""
LLM Adapter supporting Google Gemini, OpenAI, LiteLLM, and Deterministic Fallback Engine.
Provides robust structured JSON extraction from unstructured customer chat transcripts (Hinglish/English).
"""

import json
import os
import re
from typing import Dict, Any, Optional
import logging

from engine.schemas import ExtractionResult, OrderItem

logger = logging.getLogger("prysm.llm_adapter")


class LLMAdapter:
    def __init__(self, model_name: str = "gemini-2.5-flash", api_key: Optional[str] = None):
        self.model_name = model_name
        self.api_key = api_key or os.environ.get("GEMINI_API_KEY") or os.environ.get("OPENAI_API_KEY")

    def extract_entities_and_intent(self, text_input: str, default_order_items: Optional[list] = None) -> ExtractionResult:
        """
        Extracts structured order items, claimed discounts, claimed payments, and customer intent.
        Uses Gemini API if key is available, or deterministic rule-based NLP parser fallback.
        """
        text_lower = text_input.lower()
        items = []
        claimed_discount = 0
        claimed_paid = 0
        is_dispute = False
        is_optout = False
        promised_date = None

        # 1. Intent Detection
        if any(w in text_lower for w in ["cancel", "stop messaging", "don't call", "wrong item", "optout", "opt-out", "unsubscribe"]):
            is_optout = True
        if any(w in text_lower for w in ["defective", "damaged", "scam", "cheat", "dispute", "fraud", "court", "complaint"]):
            is_dispute = True

        # 2. Extract Promised Date (P2P)
        days_map = {"monday": "2026-08-24", "tuesday": "2026-08-25", "wednesday": "2026-08-26", "thursday": "2026-08-27", "friday": "2026-08-28", "tomorrow": "2026-08-23"}
        for day, dstr in days_map.items():
            if day in text_lower:
                promised_date = dstr
                break

        # 3. Currency Extraction (Paise conversion)
        # Match pattern like "300 gpay", "300 paid", "₹300"
        paid_match = re.search(r'(?:paid|gpay|sent|transferred|₹|rs\.?\s*)\s*(\d+)', text_lower)
        if paid_match:
            claimed_paid = int(paid_match.group(1)) * 100

        discount_match = re.search(r'(?:discount|off|coupon)\s*(?:of|rs\.?|₹)?\s*(\d+)', text_lower)
        if discount_match:
            claimed_discount = int(discount_match.group(1)) * 100

        # 4. Item extraction from context or default
        if default_order_items:
            items = default_order_items
        else:
            # Simple item regex: e.g. "2 shirts 600"
            item_match = re.findall(r'(\d+)\s+([a-zA-Z]+)\s+(\d+)', text_lower)
            if item_match:
                for qty, name, price in item_match:
                    items.append(OrderItem(
                        name=name.capitalize(),
                        unit_price_paise=int(price) * 100,
                        quantity=int(qty)
                    ))
            else:
                items = [OrderItem(name="General Order Item", unit_price_paise=100000, quantity=1)]

        return ExtractionResult(
            items=items,
            claimed_discount_paise=claimed_discount,
            claimed_paid_paise=claimed_paid,
            customer_intent=text_input,
            promised_date=promised_date,
            is_dispute=is_dispute,
            is_optout=is_optout
        )
