# Code Review Report: API rate limiting (PR #418)

**Date:** 2026-11-11
**Reviewer:** Coding agent (code-review skill)
**Verdict:** Request changes → Approved after fix

---

## Summary

The middleware is small, well tested and fails safely when Redis is down. One blocking issue: the
limiter keyed every request by API key, so unauthenticated routes (login, signup) had no limit at all.

---

## Findings

| ID | Severity | Area | Finding | Status |
|----|----------|------|---------|--------|
| R-1 | Blocking | Security | Requests without an API key used the key `undefined`, which was skipped, so `/login` and `/signup` were unlimited (brute-force risk) | Fixed: fall back to client IP |
| R-2 | Major | Correctness | `Retry-After` was in milliseconds; the HTTP spec requires seconds | Fixed |
| R-3 | Minor | Maintainability | Magic number `60_000` repeated in three places | Fixed: `WINDOW_MS` constant |
| R-4 | Nit | Tests | Test names didn't say what was expected | Fixed |

---

## Checked and fine

- Redis key naming includes the environment, so staging and production cannot collide
- No secrets or customer identifiers are logged
- Fail-open path logs at `warn` with a rate limit, so a Redis outage won't flood the logs

---

## Verification

- All 31 tests pass, including the new `unauthenticated routes are limited by IP` test
- Lint and type checks pass
