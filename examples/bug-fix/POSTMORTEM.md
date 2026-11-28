# Postmortem: Duplicate charges from concurrent payment webhooks

> **Example.** Fictional incident used to show a finished postmortem.

**Date:** 2026-11-15
**Author:** Coding agent (bug-diagnosis skill), reviewed by the payments team
**Severity:** SEV2
**Status:** Actions in progress

---

## 1. Summary

During a payment provider incident, retried webhooks were delivered twice within milliseconds.
Our handler recorded both, and 37 orders were charged twice over 35 minutes. A unique constraint
and an idempotent insert now make duplicate deliveries harmless.

---

## 2. Impact

| Measure | Value |
|---------|-------|
| Users or requests affected | 37 orders, 37 customers |
| Duration | 2026-11-13 14:05 → 14:40 IST |
| Data loss or corruption | None; duplicate rows were identified and reversed |
| Money or SLA impact | All 37 duplicate charges refunded within 24 hours |

---

## 3. Timeline

| Time | Event |
|------|-------|
| 14:02 | Payment provider reports degraded webhook delivery |
| 14:05 | First duplicate charge recorded |
| 14:31 | Support escalates two customer complaints to on-call |
| 14:40 | On-call pauses webhook processing; provider recovers |
| 16:10 | Root cause identified; fix and migration approved |
| 17:05 | Fix deployed and verified; webhook processing resumed |

---

## 4. Root Cause

**Symptom:** two `payments` rows for the same provider payment.

**Root cause:** the handler used check-then-insert without a database constraint, so concurrent
deliveries of the same event both passed the check.

**Causation chain:**
1. The provider retried deliveries aggressively during its incident.
2. Two copies of an event reached two API replicas about 200 ms apart.
3. Both replicas saw "not recorded yet" and both inserted.
4. Each row triggered order fulfilment and a capture, charging the customer twice.

**Why it was not caught earlier:** tests only sent each event once, and the provider's documented
"at least once" delivery was never turned into a test.

---

## 5. Fix

- **Change:** unique index on `payments.provider_payment_id` and `INSERT … ON CONFLICT DO NOTHING`.
- **Regression test:** `tests/webhooks/test_payment_idempotency.py::test_concurrent_duplicate_delivery`.
- **Verified by:** replaying the incident's webhook log in staging; no duplicates.

---

## 6. Action Items

| ID | Action | Type | Owner | Due | Status |
|----|--------|------|-------|-----|--------|
| A-1 | Alert when duplicate deliveries exceed 1% of webhooks | Detect | Payments on-call | 2026-11-22 | Open |
| A-2 | Audit the other 4 webhook handlers for check-then-insert | Prevent | Payments team | 2026-11-29 | In progress |
| A-3 | Add an "at least once delivery" test helper to the test kit | Prevent | Platform team | 2026-12-06 | Open |

---

## 7. Lessons

- **What went well:** support spotted the pattern quickly; the fix was small once the cause was clear.
- **What went badly:** the provider's delivery guarantee was documented but never tested.
- **Where we got lucky:** the incident happened at low traffic; peak traffic would have multiplied the impact.
