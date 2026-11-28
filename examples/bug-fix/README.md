# Example: Fixing a Production Bug

A walk through the `bug-fixing` workflow.

**Report from on-call:**

> "Some customers were charged twice for the same order yesterday between 14:05 and 14:40."

---

## 1. Reproduce (`bug-diagnosis`, step 1)

The agent does not touch code first. It reads the payment logs for the affected window and finds
that each double charge came from two `payment.captured` webhooks for the same payment, about
200 ms apart, during a provider incident that caused retries.

Reproduction: replay the same webhook twice concurrently against a local server. Both requests create a charge record.

## 2. Root cause (`bug-diagnosis`)

The handler checks *"is this payment already recorded?"* and then inserts. Two concurrent requests
both pass the check before either inserts. The database has no unique constraint on the provider's
payment ID, so nothing stops the second insert.

## 3. Test first (`tdd`)

The agent writes the failing tests in **[TEST_PLAN.md](TEST_PLAN.md)** before changing the handler,
including a concurrency test that reliably fails on the old code.

## 4. Fix

- Unique index on `payments.provider_payment_id`
- `INSERT … ON CONFLICT DO NOTHING`, and the handler returns 200 for duplicates so the provider stops retrying

⚠️ The migration needs approval. The agent stops and asks before running it, even in staging.

## 5. Verify and review (`code-review`)

All tests pass, including the concurrency test run 500 times. The agent reviews its own diff with
the `code-review` skill and finds no new issues.

## 6. Document

**[POSTMORTEM.md](POSTMORTEM.md)** records the timeline, root cause and follow-up actions, without blaming anyone.
