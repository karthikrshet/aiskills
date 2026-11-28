# Test Plan: Idempotent payment webhook

**Date:** 2026-11-14
**Author:** Coding agent (tdd skill)
**Spec:** Incident INC-2291 (duplicate charges)
**Status:** Implemented (green)

---

## 1. Scope

**In scope:** the `payment.captured` webhook handler and the `payments` table write.

**Out of scope:** refunding the affected customers (handled by the support team with a one-off script reviewed separately).

---

## 2. Contract Under Test

`POST /webhooks/payments` with a signed `payment.captured` event:

- creates exactly one `payments` row per `provider_payment_id`
- returns 200 for a duplicate delivery and makes no change
- returns 400 for an invalid signature and makes no change

---

## 3. Test Cases

| ID | Type | Given | When | Then | Status |
|----|------|-------|------|------|--------|
| T-001 | Happy path | No payment recorded | One valid event arrives | One row, status `captured`, response 200 | Green |
| T-002 | Regression | No payment recorded | The same event arrives twice concurrently | Exactly one row; both responses 200 | Green |
| T-003 | Edge case | Payment already recorded | A retried event arrives an hour later | No new row; response 200 | Green |
| T-004 | Error case | Any state | Event with a bad signature | No row; response 400 | Green |
| T-005 | Error case | Database unavailable | Valid event arrives | Response 503 so the provider retries; no partial row | Green |

T-002 was seen failing on the old code in 50 of 50 runs before the fix.

---

## 4. Test Data and Fixtures

- Signed event fixtures generated with the provider's test secret
- Real PostgreSQL in a test container (the bug depends on database behaviour, so it is not mocked)

---

## 5. Non-Functional Checks

| Check | Target | How it is measured | Result |
|-------|--------|--------------------|--------|
| Concurrency | No duplicates in 500 runs of T-002 | Repeated pytest run | 0 duplicates in 500 runs |
| Coverage | ≥ 90% of changed lines | coverage.py | 100% |

---

## 6. Exit Criteria

- [x] Every test case was seen failing before the implementation
- [x] All tests pass
- [x] No existing test was deleted or weakened to make the suite pass
- [x] Flaky tests: none
