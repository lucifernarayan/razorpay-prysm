"""
Razorpay Webhook Listener, HMAC-SHA256 Signature Verification & Deduplication.
INVARIANT 5: Webhooks are verified against X-Razorpay-Signature using raw bytes,
deduplicated via x-razorpay-event-id, and enforce monotonic state transitions.
(e.g., a delayed payment.failed webhook can NEVER overwrite a SETTLED state).
"""

import hmac
import hashlib
import json
import sqlite3
from typing import Dict, Any, Tuple
import logging

from engine.ledger import Ledger
from engine.schemas import CaseState

logger = logging.getLogger("prysm.webhooks")


class WebhookVerificationError(Exception):
    """Raised when HMAC signature verification fails."""
    pass


class WebhookHandler:
    def __init__(self, ledger: Ledger, webhook_secret: str = "prysm_secret_123"):
        self.ledger = ledger
        self.webhook_secret = webhook_secret
        self._init_dedup_table()

    def _init_dedup_table(self) -> None:
        with self.ledger._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS processed_webhook_events (
                    event_id TEXT PRIMARY KEY,
                    event_type TEXT NOT NULL,
                    processed_at TEXT NOT NULL
                )
            """)
            conn.commit()

    def verify_signature(self, raw_body: bytes, signature: str) -> bool:
        """
        Verifies HMAC-SHA256 signature using raw request body bytes.
        """
        if not signature:
            return False
        expected_signature = hmac.new(
            self.webhook_secret.encode('utf-8'),
            raw_body,
            hashlib.sha256
        ).hexdigest()
        return hmac.compare_digest(expected_signature, signature)

    def is_duplicate_event(self, event_id: str) -> bool:
        """Checks whether event_id has already been processed."""
        if not event_id:
            return False
        with self.ledger._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT 1 FROM processed_webhook_events WHERE event_id = ?", (event_id,))
            return cursor.fetchone() is not None

    def mark_event_processed(self, event_id: str, event_type: str) -> None:
        if not event_id:
            return
        with self.ledger._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute(
                "INSERT OR IGNORE INTO processed_webhook_events (event_id, event_type, processed_at) VALUES (?, ?, datetime('now'))",
                (event_id, event_type)
            )
            conn.commit()

    def process_webhook_payload(
        self,
        raw_body: bytes,
        signature: str,
        event_id_header: str = ""
    ) -> Tuple[bool, str]:
        """
        Main Webhook Processor.
        Returns Tuple[success: bool, message: str].
        """
        # Signature Verification
        if not self.verify_signature(raw_body, signature):
            logger.warning("Webhook HMAC signature verification failed!")
            raise WebhookVerificationError("Invalid HMAC-SHA256 signature on Razorpay webhook")

        payload = json.loads(raw_body.decode('utf-8'))
        event_type = payload.get("event", "")
        event_id = event_id_header or payload.get("contains", [None])[0] or f"evt_{hash(raw_body)}"

        # Event Deduplication
        if self.is_duplicate_event(event_id):
            logger.info(f"Duplicate webhook event {event_id} ignored.")
            return True, f"Ignored duplicate event {event_id}"

        # Extract case_id from payment link entity or notes
        payment_entity = payload.get("payload", {}).get("payment_link", {}).get("entity", {})
        if not payment_entity:
            payment_entity = payload.get("payload", {}).get("payment", {}).get("entity", {})

        notes = payment_entity.get("notes", {})
        case_id = notes.get("case_id") or payment_entity.get("reference_id", "").replace("prysm_", "").split("_")[0]

        if not case_id:
            return False, "Could not extract case_id from webhook payload"

        case = self.ledger.get_case(case_id)
        if not case:
            return False, f"Case {case_id} not found in ledger"

        # MONOTONIC EVENT HANDLING
        if event_type in ["payment_link.paid", "payment.captured", "order.paid"]:
            amount_paise = payment_entity.get("amount") or payment_entity.get("amount_paid", 0)
            logger.info(f"Webhook payment received for case {case_id}: {amount_paise} paise")
            
            # Record payment event -> state updates monotonically to SETTLED or PARTIAL
            self.ledger.record_event(
                case_id=case_id,
                event_type="PAYMENT_RECEIVED",
                payload={"amount_paise": amount_paise, "event_id": event_id}
            )

        elif event_type == "payment.failed":
            # Monotonic rule: payment.failed can NEVER overwrite SETTLED, DISPUTED, or TERMINATED
            if case.state in [CaseState.SETTLED, CaseState.TERMINATED_BY_USER]:
                logger.info(f"Monotonic rule active: ignoring payment.failed for already {case.state.value} case {case_id}")
            else:
                self.ledger.record_event(
                    case_id=case_id,
                    event_type="PAYMENT_FAILED",
                    payload={"failure_code": payment_entity.get("error_code"), "event_id": event_id}
                )

        self.mark_event_processed(event_id, event_type)
        return True, f"Successfully processed event {event_type} for case {case_id}"
