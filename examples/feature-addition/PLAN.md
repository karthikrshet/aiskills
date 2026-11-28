# Implementation Plan: API rate limiting

**Date:** 2026-11-10
**Author:** Coding agent (implementation-planning skill)
**Spec:** Issue #412
**Design:** ADR-0007 (Redis sliding-window counters)
**Status:** Approved

---

## 1. Change Inventory

| Area | Files or components | Type of change |
|------|---------------------|----------------|
| Middleware | `src/middleware/rateLimit.ts` | New |
| App wiring | `src/app.ts` | Register middleware before routes |
| Config | `src/config/limits.ts` | New defaults, overridable per plan |
| Tests | `tests/middleware/rateLimit.test.ts` | New |
| Production config | `deploy/prod/values.yaml` | New env vars ⚠️ |

⚠️ marks changes that need explicit approval.

---

## 2. Steps

### Step 1: Limit calculation, tested in isolation

- **What:** sliding-window counter functions with a fake clock
- **Files:** `src/middleware/rateLimit.ts`, tests
- **Validation:** unit tests for the window edges and key isolation
- **Reversible:** Yes — not wired into the app yet

### Step 2: Middleware with 429 responses

- **What:** apply limits per API key or IP; return 429 with `Retry-After` and `X-RateLimit-Remaining`
- **Files:** `src/middleware/rateLimit.ts`, `src/app.ts`
- **Validation:** integration tests against a test Redis
- **Reversible:** Yes — controlled by `RATE_LIMIT_ENABLED`, default off

### Step 3: Fail open when Redis is down

- **What:** if Redis errors, allow the request and log a warning
- **Validation:** test with Redis stopped
- **Reversible:** Yes

### Step 4: Enable in production

- **What:** set `RATE_LIMIT_ENABLED=true` in production
- **Files:** `deploy/prod/values.yaml`
- **Validation:** 429 rate and Redis latency on the dashboard for 24 hours
- **Reversible:** Yes — set the flag back to false

---

## 3. Approval Gates

| Before step | What needs approval | Approved by | Date |
|-------------|---------------------|-------------|------|
| 4 | Changing production configuration | Arjun M. | 2026-11-12 |

---

## 4. Risks

| Risk | Likelihood | Impact | Mitigation |
|------|-----------|--------|------------|
| Limits too low for a big customer | Medium | High | Per-plan overrides; 24-hour shadow mode logging would-be 429s first |
| Redis latency adds to every request | Low | Medium | Single round trip per request; timeout 20 ms then fail open |

---

## 5. Definition of Done

- [x] All steps complete and validated
- [x] Tests pass
- [x] Code reviewed (see REVIEW.md)
- [x] Docs and CHANGELOG updated
