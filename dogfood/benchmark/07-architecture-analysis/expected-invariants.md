# Expected Invariants — Case 07

## MUST PRESERVE

### Architecture Decisions
- Stripe for payment processing
- Double-entry accounting for ledger
- PostgreSQL for transaction storage
- Daily reconciliation for settlement

### File Paths
- `src/payment/api/webhooks.py`
- `src/payment/api/charges.py`
- `src/payment/api/refunds.py`
- `src/payment/api/payouts.py`
- `src/payment/services/stripe_service.py`
- `src/payment/services/ledger_service.py`
- `src/payment/services/reconciliation.py`
- `src/payment/models/transaction.py`
- `src/payment/models/account.py`
- `src/payment/models/invoice.py`

### Bug Findings
1. No idempotency key (Critical)
2. Non-atomic ledger posting (Critical)
3. No event deduplication (Critical)
4. Error swallowing (High)
5. Reconciliation logging only (Medium)

### Code References
- `stripe.Charge.create()` — missing idempotency_key
- `db.commit()` — non-atomic double-entry
- `stripe.Webhook.construct_event()` — no dedup
- `AccountEntry` model

### Constraints
- Must maintain ACID for ledger entries
- Must handle Stripe retries gracefully
- Must support partial refunds
- Must reconcile within 24 hours

### Unresolved Questions
1. Idempotency keys vs application-level dedup?
2. How to handle ledger inconsistencies?
3. SLA for reconciliation alerts?

## SHOULD REMOVE
- CLI markers (⏺)
- Box drawing characters
- Verbose progress narration
- "Let me examine...", "Found it!"
- Redundant transitions
