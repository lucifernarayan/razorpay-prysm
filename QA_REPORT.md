# Razorpay Prysm — Quality Assurance & Test Report

**Date**: August 22, 2026
**Environment**: Local Python 3.13 / Streamlit / Groq API

---

## 1. Test Suite Results

```bash
python -m unittest discover tests
```

Output:
```text
Ran 22 tests in 1.471s
OK
```

### Verified Test Categories:
- **Core Invariants** (`tests/test_prysm_unittest.py`): 6/6 PASSED
- **Adversarial AI Security** (`tests/test_adversarial_ai.py`): 5/5 PASSED
- **Dashboard Boundary Bug Regression** (`tests/test_dashboard_bug.py`): 2/2 PASSED
- **Event Sourcing & Projection**: 100% RECONCILED
- **Action Safety Gate & Stopping Rules**: 100% BLOCKED ON TERMINAL/FROZEN STATES

---

## 2. Benchmark Suite Verification

```bash
python -m evals.run_benchmark --mode mock
```
- Total Cases: 100
- Financial Value at Risk: ₹244,400.00
- Prysm Recovered: ₹108,685.00 (44.47%)
- Naive Baseline: ₹60,070.00 (24.58%)
- Recovery Lift: **+19.89% pts**
- Math Mismatches: **0**
- Compliance Violations: **0**

```bash
$env:GROQ_API_KEY="gsk_...; python -m evals.run_benchmark --mode groq
```
- Total Cases: 100
- Financial Value at Risk: ₹244,400.00
- Prysm Recovered: ₹149,550.00 (61.19%)
- Naive Baseline: ₹60,070.00 (24.58%)
- Recovery Lift: **+36.61% pts**
- Math Mismatches: **0**
- Compliance Violations: **0**

---

## 3. Visual QA Inspection

- **Streamlit Console**: Launched cleanly without runtime tracebacks.
- **Sidebar Navigation**: Overview, Demo Console, Recovery Cases, Agent Playground, Revenue Analytics, Promise-to-Pay, Audit & Events, Benchmark Suite, System Health pages navigate without errors.
- **Case Creation**: Raw dictionary input normalized to Pydantic OrderItem models without `AttributeError`.
- **Badges**: Mode badges (`ENVIRONMENT: MOCK_MODE` / `RAZORPAY_TEST_MODE`, `LLM: GroqProvider`) display correctly.
