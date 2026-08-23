# Razorpay Prysm: Autonomous Agentic Revenue-Recovery Engine & Promise-to-Pay Infrastructure

> **Razorpay Track 03: AI Revenue Recovery**

[![Python 3.10+](https://img.shields.io/badge/python-3.10+-blue.svg)](https://www.python.org/downloads/)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.100+-emerald.svg)](https://fastapi.tiangolo.com/)
[![Streamlit](https://img.shields.io/badge/Streamlit-1.25+-red.svg)](https://streamlit.io/)
[![Groq LLM](https://img.shields.io/badge/Groq%20LLM-Supported-orange.svg)](https://groq.com/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

---

## Executive Overview & Architectural Thesis

**Razorpay Prysm** is an autonomous agentic revenue-recovery engine and Promise-to-Pay (P2P) infrastructure built for Razorpay Track 03. It detects at-risk revenue across payment failures, abandoned checkouts, overdue receivables, partial payments, promise-to-pay commitments, customer opt-outs, and active disputes.

### Core Architectural Thesis
> *"The AI decides what intervention makes sense. Deterministic systems decide what money is actually owed, what state the case is in, whether the agent is allowed to act, what amount may be requested, and whether an action has already been executed."*

---

## 6 Core Invariants

1. **Currency Precision (Integer Paise Everywhere)**:
   All monetary fields are represented strictly as 64-bit integer paise (₹1 = 100 paise). Floating-point currency arithmetic is strictly prohibited across all schemas and operations.
2. **Deterministic Money Guard**:
   The LLM never calculates totals or discounts. The Python Math Guard verifies items and balance using exact paise equations:
   $$\text{Expected Total} = \sum (\text{unit\_price\_paise} \times \text{quantity}) - \text{claimed\_discount\_paise}$$
   $$\text{Outstanding Balance} = \max(0, \text{Expected Total} - \text{verified\_paid\_paise})$$
3. **Action Safety Gate & Stopping Rules**:
   No recovery intervention can execute if the case is `SETTLED`, `DISPUTED` (frozen), `TERMINATED_BY_USER` (opt-out), on `ACTIVE_COOLDOWN`, or has `EXHAUSTED` max attempts ($\ge 3$).
4. **Idempotency Authority & Concurrency**:
   Razorpay Payment Links API (`POST /v1/payment_links`) references are backed by local database-level uniqueness constraints `(case_id, attempt_number, action_type)` and mutex locks to eliminate race conditions between worker retries and webhooks.
5. **Webhook Monotonicity & Signature Verification**:
   Webhooks are verified against `X-Razorpay-Signature` using HMAC-SHA256 raw body bytes, deduplicated via `x-razorpay-event-id`, and enforce monotonic state transitions (e.g. a delayed `payment.failed` webhook can NEVER overwrite `SETTLED`).
6. **Benchmark & Provider Isolation**:
   Prysm supports both offline deterministic mock evaluation and real Groq LLM function calling (`openai/gpt-oss-20b`), cleanly isolated per test run.

---

## System Architecture

```
                    +------------------------------------+
                    |  Unstructured Chat / Webhook Input |
                    +------------------------------------+
                                      |
                                      v
                    +------------------------------------+
                    |  Provider Abstraction (Groq/Mock) |
                    |   Dynamic Tool-Calling Loop        |
                    +------------------------------------+
                                      |
                                      v
                    +------------------------------------+
                    |   Math Guard (engine/math_guard)   |
                    |  Deterministic Paise Calculation   |
                    +------------------------------------+
                                      |
                                      v
                    +------------------------------------+
                    | SQLite Persisted Append Event Log  |
                    |  (State Projected from Events)     |
                    +------------------------------------+
                                      |
                                      v
                    +------------------------------------+
                    | Safety Gate (recovery/action_gate) |
                    |  5 Stopping Rules & Idempotency    |
                    +------------------------------------+
                                      |
                       +--------------+--------------+
                       |                             |
                       v                             v
         [ APPROVED Action Executed ]     [ DENIED / Escalated ]
                       |                             |
                       v                             v
             Razorpay Link Dispatch          Audit Event Logged
```

---

## Tool Architecture (9 Concrete Tools)

1. `inspect_case`: Fetches event history and case state snapshot.
2. `query_ledger`: Fetches verified integer-paise outstanding balance.
3. `calculate_math_guard`: Runs Math Guard balance verification.
4. `assess_risk_profile`: Computes churn risk, default risk, dynamic discount caps, and outreach channel/tone.
5. `check_action_gate`: Validates action safety gate & stopping rules.
6. `dispatch_payment_link`: Dispatches Razorpay Payment Link.
7. `schedule_promise_to_pay`: Records P2P schedule.
8. `terminate_case`: Transitions case to `TERMINATED_BY_USER`.
9. `escalate_to_human`: Escalates case or logs dispute freeze.

---

## ⚡ Setup & Environment Configuration

### 1. Installation
```bash
git clone https://github.com/razorpay/razorpay-prysm.git
cd razorpay-prysm
pip install -r requirements.txt
```

### 2. Environment Variables
Copy `.env.example` to `.env` (or set in environment):
```bash
# Groq LLM API Settings
GROQ_API_KEY=gsk_your_groq_key_here
GROQ_MODEL=openai/gpt-oss-20b

# Razorpay Test Mode API Settings
RAZORPAY_KEY_ID=rzp_test_your_key
RAZORPAY_KEY_SECRET=your_secret
RAZORPAY_WEBHOOK_SECRET=prysm_webhook_secret_123
```

---

## 🚀 Execution Commands

### 1. Run Complete Test Suite (22 Unit & Adversarial AI Tests)
```bash
python -m unittest discover tests
```

### 2. Run Comparative Benchmark (Mock & Groq Modes)
```bash
# Offline Mock Mode Benchmark
python -m evals.run_benchmark --mode mock

# Real Groq LLM Benchmark
python -m evals.run_benchmark --mode groq
```

### 3. Launch Streamlit Operations Console
```bash
streamlit run dashboard/app.py
```

### 4. Launch FastAPI REST Backend
```bash
uvicorn main.py:app --reload --port 8000
```

---

## 🎬 5-Minute Pitch & Demo Script

- **0:00–0:30 (Problem)**: Revenue leaks through failed payments, abandoned carts, and unfulfilled promises. Show executive metrics banner.
- **0:30–1:30 (Messy Input to Math Guard)**: Enter messy Hinglish chat: *"bhai 2 shirts 600 wali, 300 abhi gpay kiya baki friday pay karunga"*. Show LLM entity extraction vs deterministic ledger truth.
- **1:30–2:30 (Visible Trajectory)**: Show step-by-step tool trace: `inspect_case` $\rightarrow$ `calculate_math_guard` $\rightarrow$ `assess_risk_profile` $\rightarrow$ `schedule_promise_to_pay`.
- **2:30–3:15 (Adversarial Stopping Rule)**: Enter *"Nahi chahiye, cancel karo."* Show agent calling `terminate_case` and halting further outreach.
- **3:15–4:00 (Webhook Settlement)**: Simulate `payment_link.paid` webhook. Show HMAC signature verification and monotonic state transition to `SETTLED`.
- **4:00–5:00 (100-Case Benchmark & Conclusion)**: Run comparative benchmark showing Prysm recovery lift (+39.43%) with 0 compliance violations.

---

## Synthetic vs. Real Revenue Disclaimer

- **Synthetic Evaluation**: Benchmark results (e.g. ₹244,400 at risk, 64.01% recovery rate) are computed across a synthetic dataset of 100 monetary cases (`evals/dataset_100.json`).
- **Test Mode API**: Prysm dispatches payment links targeting Razorpay Test Mode API endpoints (`https://api.razorpay.com/v1/payment_links`).

---

## License
MIT License. Built for Razorpay Track 03: AI Revenue Recovery.
