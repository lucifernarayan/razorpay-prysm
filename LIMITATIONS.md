# Razorpay Prysm — Realism Audit & Technical Limitations

## 1. Real vs. Simulated Distinction

### REAL IMPLEMENTATION:
- Local dynamic agent tool-calling loop (`agent/loop.py`).
- Real Groq LLM API integration (`openai/gpt-oss-20b` via OpenAI-compatible endpoint).
- Deterministic Math Guard currency calculation in 64-bit integer paise (`engine/math_guard.py`).
- Monotonic state machine DAG (`engine/state_machine.py`).
- Persisted SQLite append-only event store & state projection (`engine/ledger.py`).
- HMAC-SHA256 signature verification on raw request body bytes (`razorpay_client/webhooks.py`).
- Razorpay Payment Links API integration (`POST /v1/payment_links`).

### SIMULATED / MOCK:
- **100-Case Evaluation Dataset** (`evals/dataset_100.json`): Synthetic dataset used for offline benchmarking.
- **Mock Payment Transport**: Used during batch evaluation runs to preserve Razorpay Test API rate limits.

---

## 2. Production Limitations & Recommended Hardening

1. **Database Infrastructure**: SQLite is used for local single-process persistence. Production deployment requires PostgreSQL append-only event tables.
2. **Distributed Queue**: In-memory `asyncio.Lock` per case ID is used locally. Production deployment requires Redis HA cluster + Celery background workers.
3. **PII Controls**: Customer phone numbers and emails are stored in plain text in local SQLite DB. Production requires field-level PII encryption at rest.
4. **Merchant Auth Isolation**: Single merchant ID (`merchant_prysm_01`) default. Production requires multi-tenant JWT merchant isolation.
