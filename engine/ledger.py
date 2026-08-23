"""
Persisted Append-Only Sub-Ledger & State Projection Engine for Razorpay Prysm.
INVARIANT: Event sourcing requires appending immutable events to disk storage (SQLite).
Case states and balances are projected deterministically from the sequence of events.
"""

import sqlite3
import json
import uuid
import os
from typing import List, Optional, Dict, Any
from datetime import datetime

from engine.schemas import RecoveryCase, CaseState, Event, OrderItem
from engine.math_guard import calculate_and_verify_balance
from engine.state_machine import validate_state_transition, is_hard_terminal


class LedgerError(Exception):
    """Raised when ledger persistence or projection fails."""
    pass


class Ledger:
    def __init__(self, db_path: str = "prysm_ledger.db"):
        self.db_path = db_path
        self._init_db()

    def _get_connection(self) -> sqlite3.Connection:
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        return conn

    def _init_db(self) -> None:
        """Initializes SQLite schema for events and cases."""
        with self._get_connection() as conn:
            cursor = conn.cursor()
            # Append-only Event Store Table
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS events (
                    event_id TEXT PRIMARY KEY,
                    case_id TEXT NOT NULL,
                    event_type TEXT NOT NULL,
                    payload TEXT NOT NULL,
                    timestamp TEXT NOT NULL
                )
            """)
            cursor.execute("CREATE INDEX IF NOT EXISTS idx_events_case_id ON events(case_id)")

            # Materialized Cases Cache Table for fast indexing
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS cases (
                    id TEXT PRIMARY KEY,
                    merchant_id TEXT NOT NULL,
                    order_id TEXT NOT NULL,
                    customer_name TEXT,
                    customer_phone TEXT,
                    customer_email TEXT,
                    state TEXT NOT NULL,
                    items_json TEXT NOT NULL,
                    claimed_discount_paise INTEGER NOT NULL,
                    expected_amount_paise INTEGER NOT NULL,
                    verified_paid_paise INTEGER NOT NULL,
                    outstanding_balance_paise INTEGER NOT NULL,
                    attempt_count INTEGER NOT NULL,
                    last_attempt_at TEXT,
                    cooldown_until TEXT,
                    promise_date TEXT,
                    created_at TEXT NOT NULL,
                    updated_at TEXT NOT NULL
                )
            """)

            # Unique Constraint for DB-level Idempotency Authority: (case_id, attempt_number, action_type)
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS idempotency_locks (
                    lock_key TEXT PRIMARY KEY,
                    case_id TEXT NOT NULL,
                    attempt_number INTEGER NOT NULL,
                    action_type TEXT NOT NULL,
                    created_at TEXT NOT NULL
                )
            """)
            conn.commit()

    def create_case(
        self,
        case_id: str,
        order_id: str,
        items: List[Any],
        claimed_discount_paise: int = 0,
        merchant_id: str = "merchant_prysm_01",
        customer_name: str = "Customer",
        customer_phone: str = "+919999999999",
        customer_email: str = "customer@example.com",
    ) -> RecoveryCase:
        """Initializes a new recovery case and logs CASE_CREATED event."""
        # Boundary normalization: ensure items are strongly-typed OrderItem Pydantic instances
        typed_items: List[OrderItem] = []
        for it in items:
            if isinstance(it, OrderItem):
                typed_items.append(it)
            elif isinstance(it, dict):
                typed_items.append(OrderItem(**it))
            else:
                raise ValueError(f"Invalid item type: {type(it)}. Must be OrderItem or dict.")

        expected_total, outstanding = calculate_and_verify_balance(typed_items, claimed_discount_paise, 0)

        case = RecoveryCase(
            id=case_id,
            merchant_id=merchant_id,
            order_id=order_id,
            customer_name=customer_name,
            customer_phone=customer_phone,
            customer_email=customer_email,
            state=CaseState.OPEN,
            items=typed_items,
            claimed_discount_paise=claimed_discount_paise,
            expected_amount_paise=expected_total,
            verified_paid_paise=0,
            outstanding_balance_paise=outstanding,
            attempt_count=0,
            created_at=datetime.utcnow(),
            updated_at=datetime.utcnow()
        )

        self._save_case_snapshot(case)
        self.record_event(
            case_id=case_id,
            event_type="CASE_CREATED",
            payload={
                "order_id": order_id,
                "expected_amount_paise": expected_total,
                "outstanding_balance_paise": outstanding,
                "items": [item.model_dump() for item in typed_items],
                "claimed_discount_paise": claimed_discount_paise
            }
        )
        return case

    def _save_case_snapshot(self, case: RecoveryCase) -> None:
        items_json = json.dumps([item.model_dump() for item in case.items])
        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("""
                INSERT INTO cases (
                    id, merchant_id, order_id, customer_name, customer_phone, customer_email,
                    state, items_json, claimed_discount_paise, expected_amount_paise,
                    verified_paid_paise, outstanding_balance_paise, attempt_count,
                    last_attempt_at, cooldown_until, promise_date, created_at, updated_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                ON CONFLICT(id) DO UPDATE SET
                    state=excluded.state,
                    items_json=excluded.items_json,
                    claimed_discount_paise=excluded.claimed_discount_paise,
                    expected_amount_paise=excluded.expected_amount_paise,
                    verified_paid_paise=excluded.verified_paid_paise,
                    outstanding_balance_paise=excluded.outstanding_balance_paise,
                    attempt_count=excluded.attempt_count,
                    last_attempt_at=excluded.last_attempt_at,
                    cooldown_until=excluded.cooldown_until,
                    promise_date=excluded.promise_date,
                    updated_at=excluded.updated_at
            """, (
                case.id, case.merchant_id, case.order_id, case.customer_name,
                case.customer_phone, case.customer_email, case.state.value,
                items_json, case.claimed_discount_paise, case.expected_amount_paise,
                case.verified_paid_paise, case.outstanding_balance_paise, case.attempt_count,
                case.last_attempt_at.isoformat() if case.last_attempt_at else None,
                case.cooldown_until.isoformat() if case.cooldown_until else None,
                case.promise_date,
                case.created_at.isoformat(),
                case.updated_at.isoformat()
            ))
            conn.commit()

    def record_event(self, case_id: str, event_type: str, payload: Dict[str, Any]) -> Event:
        """Appends an immutable event to SQLite event store and updates projected case state."""
        event_id = f"evt_{uuid.uuid4().hex[:12]}"
        timestamp = datetime.utcnow()
        event = Event(
            event_id=event_id,
            case_id=case_id,
            event_type=event_type,
            payload=payload,
            timestamp=timestamp
        )

        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("""
                INSERT INTO events (event_id, case_id, event_type, payload, timestamp)
                VALUES (?, ?, ?, ?, ?)
            """, (
                event.event_id, event.case_id, event.event_type,
                json.dumps(event.payload), event.timestamp.isoformat()
            ))
            conn.commit()

        # Re-project state from event log to guarantee event-sourcing integrity
        self.project_case_state(case_id)
        return event

    def get_events(self, case_id: str) -> List[Event]:
        """Fetches all chronological events for a given case_id."""
        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT * FROM events WHERE case_id = ? ORDER BY timestamp ASC", (case_id,))
            rows = cursor.fetchall()
            events = []
            for r in rows:
                events.append(Event(
                    event_id=r["event_id"],
                    case_id=r["case_id"],
                    event_type=r["event_type"],
                    payload=json.loads(r["payload"]),
                    timestamp=datetime.fromisoformat(r["timestamp"])
                ))
            return events

    def project_case_state(self, case_id: str) -> RecoveryCase:
        """
        Derives and projects the RecoveryCase state strictly from the append-only event stream.
        """
        events = self.get_events(case_id)
        if not events:
            raise LedgerError(f"No events found for case_id {case_id}")

        current_case: Optional[RecoveryCase] = None

        for evt in events:
            p = evt.payload
            if evt.event_type == "CASE_CREATED":
                items = [OrderItem(**item) for item in p.get("items", [])]
                current_case = RecoveryCase(
                    id=case_id,
                    order_id=p.get("order_id", ""),
                    items=items,
                    claimed_discount_paise=p.get("claimed_discount_paise", 0),
                    expected_amount_paise=p.get("expected_amount_paise", 0),
                    verified_paid_paise=0,
                    outstanding_balance_paise=p.get("outstanding_balance_paise", 0),
                    state=CaseState.OPEN,
                    created_at=evt.timestamp,
                    updated_at=evt.timestamp
                )

            elif current_case is not None:
                current_case.updated_at = evt.timestamp

                if evt.event_type == "PAYMENT_RECEIVED":
                    added_paid = p.get("amount_paise", 0)
                    new_verified_paid = current_case.verified_paid_paise + added_paid
                    current_case.verified_paid_paise = new_verified_paid
                    current_case.outstanding_balance_paise = max(
                        0, current_case.expected_amount_paise - new_verified_paid
                    )
                    if current_case.outstanding_balance_paise == 0:
                        validate_state_transition(current_case.state, CaseState.SETTLED)
                        current_case.state = CaseState.SETTLED
                    else:
                        validate_state_transition(current_case.state, CaseState.PARTIAL)
                        current_case.state = CaseState.PARTIAL

                elif evt.event_type == "STATE_CHANGED":
                    new_state = CaseState(p["new_state"])
                    validate_state_transition(current_case.state, new_state)
                    current_case.state = new_state

                elif evt.event_type == "ATTEMPT_LOGGED":
                    current_case.attempt_count += 1
                    current_case.last_attempt_at = evt.timestamp
                    if p.get("cooldown_until"):
                        current_case.cooldown_until = datetime.fromisoformat(p["cooldown_until"])

                elif evt.event_type == "PROMISE_TO_PAY_LOGGED":
                    validate_state_transition(current_case.state, CaseState.PROMISED_TO_PAY)
                    current_case.state = CaseState.PROMISED_TO_PAY
                    current_case.promise_date = p.get("promise_date")

                elif evt.event_type == "DISPUTE_LOGGED":
                    validate_state_transition(current_case.state, CaseState.DISPUTED)
                    current_case.state = CaseState.DISPUTED

                elif evt.event_type == "TERMINATION_LOGGED":
                    validate_state_transition(current_case.state, CaseState.TERMINATED_BY_USER)
                    current_case.state = CaseState.TERMINATED_BY_USER

        if current_case is None:
            raise LedgerError(f"Could not project state for case_id {case_id}")

        self._save_case_snapshot(current_case)
        return current_case

    def get_case(self, case_id: str) -> Optional[RecoveryCase]:
        """Retrieves snapshot of RecoveryCase from DB or projects from events."""
        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT * FROM cases WHERE id = ?", (case_id,))
            row = cursor.fetchone()
            if not row:
                return None
            items = [OrderItem(**item) for item in json.loads(row["items_json"])]
            return RecoveryCase(
                id=row["id"],
                merchant_id=row["merchant_id"],
                order_id=row["order_id"],
                customer_name=row["customer_name"],
                customer_phone=row["customer_phone"],
                customer_email=row["customer_email"],
                state=CaseState(row["state"]),
                items=items,
                claimed_discount_paise=row["claimed_discount_paise"],
                expected_amount_paise=row["expected_amount_paise"],
                verified_paid_paise=row["verified_paid_paise"],
                outstanding_balance_paise=row["outstanding_balance_paise"],
                attempt_count=row["attempt_count"],
                last_attempt_at=datetime.fromisoformat(row["last_attempt_at"]) if row["last_attempt_at"] else None,
                cooldown_until=datetime.fromisoformat(row["cooldown_until"]) if row["cooldown_until"] else None,
                promise_date=row["promise_date"],
                created_at=datetime.fromisoformat(row["created_at"]),
                updated_at=datetime.fromisoformat(row["updated_at"])
            )

    def list_cases(self) -> List[RecoveryCase]:
        """Lists all recovery cases in ledger."""
        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT id FROM cases")
            rows = cursor.fetchall()
            return [self.get_case(r["id"]) for r in rows if self.get_case(r["id"]) is not None]

    def register_idempotency_lock(self, case_id: str, attempt_number: int, action_type: str) -> bool:
        """
        Enforces DB-level uniqueness constraint for (case_id, attempt_number, action_type).
        Returns True if lock acquired successfully, False if already attempted.
        """
        lock_key = f"lock_{case_id}_{attempt_number}_{action_type}"
        now_str = datetime.utcnow().isoformat()
        try:
            with self._get_connection() as conn:
                cursor = conn.cursor()
                cursor.execute("""
                    INSERT INTO idempotency_locks (lock_key, case_id, attempt_number, action_type, created_at)
                    VALUES (?, ?, ?, ?, ?)
                """, (lock_key, case_id, attempt_number, action_type, now_str))
                conn.commit()
                return True
        except sqlite3.IntegrityError:
            # Key already exists! Idempotency violation prevented.
            return False
