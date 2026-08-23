# AUDIT REPORT: Razorpay Prysm Forensic Inspection

**Project**: Razorpay Prysm — Autonomous Agentic Revenue-Recovery Engine & Promise-to-Pay Infrastructure
**Track**: Razorpay AI Buildathon — Track 03: AI Revenue Recovery
**Audit Date**: August 22, 2026

---

## A. CLAIMED ARCHITECTURE & CAPABILITIES

1. **Autonomous Agentic Loop**: Claimed 9 concrete executable tools (`inspect_case`, `query_ledger`, `calculate_math_guard`, `assess_risk_profile`, `check_action_gate`, `dispatch_payment_link`, `schedule_promise_to_pay`, `terminate_case`, `escalate_to_human`) operating in a closed-loop reasoning pipeline.
2. **Deterministic Money Guard**: Claimed integer paise precision (zero float arithmetic), deterministic calculation of Expected Total and Outstanding Balance via Python Math Guard.
3. **Event-Sourced Ledger**: Claimed persisted append-only SQLite event store deriving case state snapshot strictly from historical events.
4. **State Machine & Dispute Semantics**: Claimed `DISPUTED` state is recovery-terminal (frozen), but un-freezable back to `OPEN`/`SETTLED` upon dispute resolution.
5. **Action Safety Gate & Idempotency**: Claimed 5 compliance stopping rules + database-level uniqueness constraint `(case_id, attempt_number, action_type)` preventing concurrent/duplicate dispatches.
6. **Razorpay Client & Webhook Monotonicity**: Claimed HMAC-SHA256 signature verification on raw bytes, `x-razorpay-event-id` deduplication, and non-revertible monotonic state progression.
7. **100-Case Evaluation Benchmark & Baseline Comparison**: Claimed Prysm achieves +39.43% recovery lift over a Naive 1-Shot Baseline with 0% math mismatches and 0 compliance violations.

---

## B. ACTUALLY IMPLEMENTED

- `engine/schemas.py`: All Pydantic v2 schemas use integer paise fields. Implements float validators throwing `ValueError` if currency floats are provided.
- `engine/math_guard.py`: Implements `calculate_and_verify_balance` enforcing non-negative prices, strict integer arithmetic, raising `MathValidationError` when claims exceed subtotal or floats are passed.
- `engine/state_machine.py`: Implements monotonic transitions DAG. `DISPUTED` freezes recovery actions, hard terminal states (`SETTLED`, `TERMINATED_BY_USER`, `ESCALATED_MAX_ATTEMPTS`) reject transitions to active states.
- `engine/ledger.py`: Implements SQLite append-only `events` table and snapshot projection (`project_case_state`). Enforces `idempotency_locks` table with UNIQUE `(case_id, attempt_number, action_type)`.
- `recovery/risk_engine.py`: Calculates churn risk, default risk, dynamic discount caps, and outreach channel/tone recommendations.
- `recovery/action_gate.py`: Implements 5 stopping rules and registers idempotency locks in local DB.
- `razorpay_client/webhooks.py`: Verifies HMAC-SHA256 signatures against raw request body bytes and deduplicates using `processed_webhook_events`.
- `evals/run_benchmark.py`: Runs 100-case comparative evaluation against `NaiveBaselineRunner`.
- `dashboard/app.py`: Streamlit console featuring metric cards, live side-by-side view, dark monospaced tool call logs, and comparative charts.

---

## C. MISSING

- **Real LLM Multi-Step Re-planning Loop**: The agent currently executes a fixed, linear Python `process_case_trigger` pipeline rather than a dynamic while-loop that observes tool outputs, invokes LLM function-calling tools iteratively, and replans dynamically.
- **Production Infrastructure**: Missing PostgreSQL migration, Redis HA cluster, celery/rq async queue workers, rate limiters, PII encryption at rest, real merchant authentication.

---

## D. PARTIALLY IMPLEMENTED

- **Agent Tool Execution (`agent/loop.py`)**: All 9 tools exist in `agent/tools.py` and are called during `process_case_trigger`, but the control flow is hardcoded in Python code rather than dynamically orchestrated by an LLM model loop.
- **Idempotency Lock Cleanup in Benchmark**: Idempotency locks in `idempotency_locks` table persist across benchmark test runs unless the DB is deleted, causing subsequent runs on the same case ID to hit `ERR_IDEMPOTENCY_LOCK_FAILED` and fallback to `TERMINATE`.

---

## E. UNVERIFIED

- **Live Real-LLM Function Calling**: Unverified with live Gemini/OpenAI API key (per user instruction to perform audit using mock/fallback engine first).
- **Live Production Razorpay Webhook Infrastructure**: Unverified against actual Razorpay production endpoints (tested via mock transport and HMAC signature simulator).

---

## F. FALSE OR MISLEADING CLAIMS

1. **"Dynamic Multi-Step Agentic Replanning"**: Claiming that the agent autonomously decides tool execution order and replans based on intermediate tool outputs is misleading. In reality, `agent/loop.py` executes a fixed sequential Python control flow.
2. **"50% Action Selection Accuracy is a Reasoning Flaw"**: The 50% accuracy score in benchmark re-runs was caused by leftover `idempotency_locks` entries blocking attempt #1 on second passes, forcing the Action Gate to deny execution and fallback to `TERMINATE`, rather than an LLM reasoning failure.
