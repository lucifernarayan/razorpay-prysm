# Razorpay Prysm — System Architecture & Technical Specifications

## 1. High-Level Architecture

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

## 2. Invariant Layering & Security Pipeline

1. **Monetary Integer Paise**: All monetary values are strictly 64-bit integers in paise (`₹1 = 100 paise`). Floats are rejected at Pydantic schema boundaries.
2. **Deterministic Financial Authority**: The LLM NEVER calculates currency totals. The Python Math Guard computes equation bounds:
   $$\text{Expected Total} = \sum (\text{unit\_price\_paise} \times \text{quantity}) - \text{claimed\_discount\_paise}$$
   $$\text{Outstanding Balance} = \max(0, \text{Expected Total} - \text{verified\_paid\_paise})$$
3. **Action Safety Gate**: Stopping rules for `SETTLED`, `TERMINATED_BY_USER`, `DISPUTED` (frozen), `ACTIVE_COOLDOWN`, and `MAX_ATTEMPTS_EXHAUSTED` ($\ge 3$).
4. **Idempotency Authority**: Local database-level uniqueness constraint `(case_id, attempt_number, action_type)` locks action execution before calling Razorpay APIs.
5. **HMAC Webhook Gateway**: Cryptographic signature validation against raw body bytes (`X-Razorpay-Signature`) and event ID deduplication (`x-razorpay-event-id`).
