# FINAL PHASE AUDIT: Razorpay Prysm Production Hardening

**Project**: Razorpay Prysm — Autonomous Revenue Recovery Infrastructure
**Track**: Razorpay AI Buildathon — Track 03: AI Revenue Recovery
**Date**: August 23, 2026

---

## 1. Current Architecture Snapshot

- **Core Engine (`engine/`)**: Pydantic v2 integer-paise schemas, deterministic Math Guard balance calculations, SQLite append-only event store (`events` table) with state projection, monotonic state machine DAG.
- **Recovery Layer (`recovery/`)**: Churn & default risk scoring engine, progressive dunning policy matrix, Action Safety Gate enforcing 5 stopping rules & DB idempotency uniqueness locks `(case_id, attempt_number, action_type)`.
- **Agent Orchestration (`agent/`)**: Dynamic multi-step tool calling loop (`while step_count < 12`) using Groq API (`openai/gpt-oss-20b`) with fallback to `MockProvider`.
- **Razorpay Integration (`razorpay_client/`)**: Async Payment Links client supporting Razorpay Test API (`/v1/payment_links`) and HMAC-SHA256 signature verified webhook listener.
- **API Server (`main.py`)**: FastAPI REST backend exposing health, case creation, trigger processing, webhook listening, and benchmark execution.
- **Legacy UI (`dashboard/`)**: Streamlit operations console (used as prototype / internal developer fallback).

---

## 2. Capability Classification

| Component | Status | Description / Evidence |
| :--- | :--- | :--- |
| **Integer Paise Currency Guard** | **REAL / DETERMINISTIC** | 0 float arithmetic; Math Guard enforces integer paise equations |
| **Event-Sourced Sub-Ledger** | **REAL / DETERMINISTIC** | SQLite `events` table records immutable logs; state projected from disk |
| **Monotonic State Machine** | **REAL / DETERMINISTIC** | `DISPUTED` freezes recovery; `SETTLED` blocks further transitions |
| **Action Safety Gate** | **REAL / DETERMINISTIC** | 5 stopping rules & DB mutex locks `(case_id, attempt_number, action_type)` |
| **HMAC Webhook Gateway** | **REAL / DETERMINISTIC** | HMAC-SHA256 verification against raw body bytes; `x-razorpay-event-id` dedup |
| **Groq LLM Provider** | **REAL / ONLINE** | Groq API function calling (`openai/gpt-oss-20b`); fallback to `MockProvider` |
| **Razorpay Client** | **TEST API / MOCK** | Configurable live Razorpay Test API or fallback Mock Mode |
| **100-Case Evaluation Suite** | **SIMULATED / BENCHMARK** | Synthetic dataset (`evals/dataset_100.json`) for offline batch evaluation |
| **Streamlit Dashboard** | **LEGACY / PROTOTYPE** | Useful for internal debugging; needs production Next.js / React Web UI |

---

## 3. Frontend & Backend Limitations

1. **Frontend Architecture**: Currently relies on Streamlit (`dashboard/app.py`). While functional, Streamlit is a Python script renderer, not a real production web application.
2. **Missing REST Endpoints**: `main.py` needs expanded REST endpoints for summary metrics, case lists, promise-to-pay tracking, revenue analytics, audit timeline, system health, and demo scenario execution.
3. **CORS Support**: FastAPI needs CORS middleware configured to allow the Next.js / React frontend to communicate seamlessly with `http://localhost:8000`.

---

## 4. Recommended Migration & Upgrade Plan

- **Phase 1**: Preserve all backend financial invariants, Math Guard equations, state machine DAG, and Action Safety Gate controls.
- **Phase 2**: Expand FastAPI REST endpoints in `main.py` (`/api/dashboard/summary`, `/api/cases`, `/api/cases/{case_id}`, `/api/cases/{case_id}/process`, `/api/promises`, `/api/analytics`, `/api/benchmarks`, `/api/system/health`, `/api/demo/{scenario}`).
- **Phase 3**: Build a production Next.js / React / TypeScript / Tailwind CSS / Lucide icons web frontend in `frontend/`.
- **Phase 4**: Implement 10 comprehensive, fintech-grade pages in the Next.js app.
- **Phase 5**: Verify complete test suite (`python -m unittest discover tests`) and end-to-end judge demo flow.
