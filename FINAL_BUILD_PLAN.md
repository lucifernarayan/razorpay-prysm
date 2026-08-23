# FINAL BUILD PLAN: Razorpay Prysm Production Shipping

**Project**: Razorpay Prysm — Autonomous Agentic Revenue-Recovery Engine & Promise-to-Pay Infrastructure
**Track**: Razorpay AI Buildathon — Track 03: AI Revenue Recovery
**Engineer**: Principal AI Architect & Staff Backend Systems Engineer
**Date**: August 22, 2026

---

## 1. Current Implementation Snapshot

The existing codebase contains solid financial and compliance engines:
- **Engine**: Integer paise schema, deterministic Math Guard, SQLite append-only event-sourced ledger, monotonic state machine.
- **Recovery**: Risk engine, dunning policy matrix, Action Safety Gate with DB idempotency locks.
- **Razorpay Integration**: Async httpx client with mock mode and HMAC-SHA256 signature verification.
- **Evaluations**: 100-case dataset with ground-truth boundaries and comparative benchmark runner.
- **Dashboard**: Streamlit operations console with metric cards, live case playground, audit telemetry, and benchmark charts.

---

## 2. Components to Preserve (Solid Invariants)

1. **Integer Paise Financial Precision** (`engine/schemas.py`, `engine/math_guard.py`): Zero float arithmetic for currency.
2. **SQLite Event-Sourced Sub-Ledger** (`engine/ledger.py`): Immutable event logging and deterministic state projection.
3. **Monotonic State Machine & Dispute Semantics** (`engine/state_machine.py`): `DISPUTED` state freezes recovery; hard terminal states block transition out.
4. **Action Safety Gate** (`recovery/action_gate.py`): Enforces 5 stopping rules and database-level idempotency locks.
5. **HMAC Signature Verification & Deduplication** (`razorpay_client/webhooks.py`): Cryptographic payload validation and event ID deduplication.

---

## 3. Key Upgrades to Implement

1. **LLM Provider Abstraction Layer (`agent/llm/`)**:
   - `agent/llm/base.py`: Abstract provider interface defining tool-calling standard.
   - `agent/llm/groq_provider.py`: Real Groq LLM integration using OpenAI-compatible API protocol.
   - `agent/llm/mock_provider.py`: Deterministic fallback mock provider for test suite and offline benchmarks.
2. **True Dynamic Agent Reasoning Loop (`agent/loop.py`)**:
   - Replaces fixed sequential control flow with an iterative `while not terminal:` loop (up to `MAX_AGENT_STEPS = 12`).
   - Dynamic tool selection, tool result observation, and closed-loop replanning.
   - Strict side-effect gating (LLM requests action $\rightarrow$ Math Guard & Action Gate authorize).
3. **Benchmark Environment Isolation (`evals/run_benchmark.py`)**:
   - Isolated database creation per benchmark execution to eliminate idempotency lock collisions across test runs.
   - Support Mode A (Mock Agent) and Mode B (Real LLM Provider).
4. **Razorpay Test API Integration (`razorpay_client/client.py`)**:
   - Configurable live Razorpay Test API dispatch using `RAZORPAY_KEY_ID` & `RAZORPAY_KEY_SECRET` with fallback to Mock Mode.
5. **End-to-End Demo Mode & Trace Capture (`dashboard/app.py` & `artifacts/demo_trace.json`)**:
   - One-click 2-minute demo flow covering 5 representative recovery scenarios.
6. **Security Hardening (`.env.example`)**:
   - Environment-based key configuration (`GROQ_API_KEY`, `RAZORPAY_KEY_ID`, `RAZORPAY_KEY_SECRET`, `RAZORPAY_WEBHOOK_SECRET`).

---

## 4. Execution Sequence

1. **Phase 2**: Build `agent/llm/base.py`, `agent/llm/groq_provider.py`, `agent/llm/mock_provider.py`, and `.env.example`.
2. **Phase 3 & 4 & 5**: Refactor `agent/loop.py` into a dynamic multi-step tool-calling while-loop with tool permission tiers.
3. **Phase 6 & 7**: Implement closed-loop replanning and financial authority assertions.
4. **Phase 8**: Refine system prompts in `agent/prompts.py` for function-calling.
5. **Phase 9 & 10**: Enhance `razorpay_client/client.py` and capture `artifacts/demo_trace.json`.
6. **Phase 11 & 12 & 13**: Fix benchmark DB isolation in `evals/run_benchmark.py` and implement dual-mode benchmarks.
7. **Phase 14 & 15**: Implement adversarial AI test suite in `tests/test_adversarial_ai.py`.
8. **Phase 16 & 17 & 18**: Upgrade `dashboard/app.py` with Demo Mode toggle and structured observability.
9. **Phase 19 & 20 & 21 & 22**: Run full test suite, verify security, update README, and generate `FINAL_SHIP_REPORT.md`.
