# Razorpay Prysm — 5-Minute Pitch & Live Demo Script

## Demo Overview
Demonstrates Razorpay Prysm's ability to diagnose messy Hinglish customer communication, enforce deterministic financial authority, check Action Safety Gate rules, dispatch Razorpay Payment Links, process webhooks, and halt post-settlement outreach.

---

## Step-by-Step Script

### 0:00–0:30 — Problem & Executive Overview
- **Visual**: Streamlit Operations Console (`streamlit run dashboard/app.py`) $\rightarrow$ **📊 Overview Page**.
- **Speaker**: *"Revenue doesn't disappear at checkout. It leaks through payment failures, abandoned checkouts, overdue balances, and broken promises. Here we see ₹244.4K at risk across 100 test cases."*

### 0:30–1:30 — Messy Hinglish Input & Financial Authority
- **Visual**: **🤖 Agent Playground** tab.
- **Input Text**: `"bhai 2 shirts 600 wali, 300 abhi gpay kiya baki friday pay karunga"`
- **Speaker**: *"Notice how the customer claims they paid ₹300 via GPay. Watch how Prysm handles this. The LLM extracts the customer claim of ₹300, but our deterministic Math Guard asserts verified ledger payment as ₹0. Outstanding balance remains exactly ₹1,200 (120,000 paise). The LLM is never given financial authority."*

### 1:30–2:30 — Visible Agent Trajectory & Promise-to-Pay Logging
- **Visual**: Click **🚀 Execute Autonomous Recovery Cycle**. Inspect dark monospaced tool call trace.
- **Speaker**: *"The agent executes its dynamic tool-calling loop: inspect_case -> calculate_math_guard -> schedule_promise_to_pay. The commitment is logged for Friday, August 28."*

### 2:30–3:15 — Adversarial Safety & Opt-Out Stopping Rule
- **Visual**: Enter `"Nahi chahiye, cancel karo."`
- **Speaker**: *"Now watch an adversarial opt-out input. The agent detects intent and calls terminate_case. State transitions to TERMINATED_BY_USER. Action Gate immediately freezes all future nudges."*

### 3:15–4:00 — Webhook Settlement & Recovery Halt
- **Visual**: **🎬 2-Min Demo Console** $\rightarrow$ Scenario 5 (Payment Captured).
- **Speaker**: *"When Razorpay dispatches a payment_link.paid webhook, Prysm verifies HMAC-SHA256 signature against raw body bytes, deduplicates the event ID, and transitions state to SETTLED. Subsequent dunning crons immediately receive a TERMINATE diagnosis with 0 post-settlement nudges."*

### 4:00–5:00 — Benchmark & Summary
- **Visual**: **⚡ Benchmark Suite** tab.
- **Speaker**: *"Our 100-case evaluation suite shows a +36.61% recovery lift over a Naive Baseline, with 0 math mismatches and 0 compliance violations."*
