"""
Async Razorpay Payment Links API Client.
Targeting Razorpay Payment Links API (/v1/payment_links).
INVARIANT 1: Integer paise sent to Razorpay API (e.g., ₹300.00 -> 30000 paise).
INVARIANT 4: reference_id generated using local DB authority.
Supports Razorpay Test Mode API and Fallback Mock Mode with clear execution logs.
"""

import httpx
import os
import uuid
from typing import Dict, Any, Optional
import logging

logger = logging.getLogger("prysm.razorpay_client")


class RazorpayAPIError(Exception):
    """Raised when Razorpay API returns error status."""
    pass


class RazorpayClient:
    def __init__(
        self,
        key_id: Optional[str] = None,
        key_secret: Optional[str] = None,
        mock_mode: Optional[bool] = None
    ):
        self.key_id = key_id or os.environ.get("RAZORPAY_KEY_ID")
        self.key_secret = key_secret or os.environ.get("RAZORPAY_KEY_SECRET")

        if mock_mode is not None:
            self.mock_mode = mock_mode
        else:
            # Automatic detection: Mock mode if keys absent or set to placeholders
            self.mock_mode = not bool(self.key_id and self.key_secret and "rzp_test_mock" not in self.key_id)

        self.base_url = "https://api.razorpay.com/v1"
        mode_str = "MOCK MODE (Simulation)" if self.mock_mode else "RAZORPAY TEST MODE (Live API)"
        logger.info(f"Initialized RazorpayClient in {mode_str}")

    def get_execution_mode(self) -> str:
        return "MOCK_MODE" if self.mock_mode else "RAZORPAY_TEST_MODE"

    async def create_payment_link(
        self,
        case_id: str,
        amount_paise: int,
        description: str,
        attempt_number: int,
        customer_name: str = "Customer",
        customer_phone: str = "+919999999999",
        customer_email: str = "customer@example.com",
    ) -> Dict[str, Any]:
        """
        Dispatches Razorpay Payment Link POST request.
        Amount must be strictly in integer paise.
        Reference ID formatted using local DB idempotency key pattern.
        """
        if not isinstance(amount_paise, int) or amount_paise <= 0:
            raise ValueError(f"Invalid amount_paise: {amount_paise}. Must be integer > 0.")

        reference_id = f"prysm_{case_id}_{attempt_number}"

        payload = {
            "amount": amount_paise,
            "currency": "INR",
            "accept_partial": False,
            "reference_id": reference_id,
            "description": description,
            "customer": {
                "name": customer_name,
                "contact": customer_phone,
                "email": customer_email
            },
            "notify": {
                "sms": True,
                "email": True
            },
            "reminder_enable": False, # Prysm manages reminder schedules autonomously
            "notes": {
                "source": "Razorpay_Prysm_Engine",
                "case_id": case_id,
                "attempt_number": str(attempt_number)
            }
        }

        if self.mock_mode:
            link_id = f"plink_{uuid.uuid4().hex[:12]}"
            short_url = f"https://rzp.io/i/{link_id[:8]}"
            logger.info(f"[MOCK MODE] Created payment link {link_id} for {amount_paise} paise ({short_url})")
            return {
                "id": link_id,
                "entity": "payment_link",
                "amount": amount_paise,
                "currency": "INR",
                "status": "created",
                "reference_id": reference_id,
                "short_url": short_url,
                "execution_mode": "MOCK_MODE"
            }

        logger.info(f"[RAZORPAY TEST MODE API] Dispatching POST /v1/payment_links for {amount_paise} paise...")
        async with httpx.AsyncClient(auth=(self.key_id, self.key_secret), timeout=10.0) as client:
            response = await client.post(
                f"{self.base_url}/payment_links",
                json=payload,
                headers={"Content-Type": "application/json"}
            )
            if response.status_code not in (200, 201):
                logger.error(f"Razorpay API Error ({response.status_code}): {response.text}")
                raise RazorpayAPIError(f"Razorpay API failed ({response.status_code}): {response.text}")
            
            res_json = response.json()
            res_json["execution_mode"] = "RAZORPAY_TEST_MODE"
            return res_json
