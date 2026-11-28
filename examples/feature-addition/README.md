# Example: Adding a Feature

A walk through the `feature-development` workflow.

**User request:**

> "Add rate limiting to our public REST API."

---

## 1. Discovery (`repository-discovery`)

- Express API in `src/`, middleware in `src/middleware/`
- Redis already used for sessions
- Three API replicas behind a load balancer, so in-memory counters would not work

## 2. Requirements (`requirements-analysis` + `requirement-clarification`)

The request leaves the important questions open. The agent asks:

- Limit per IP or per API key? → *Per API key; per IP for unauthenticated routes.*
- What limit? → *Configurable; default 100 requests per minute.*
- What happens at the limit? → *HTTP 429 with a `Retry-After` header.*

## 3. Architecture (`architecture-design`)

Sliding-window counters in Redis (shared across replicas), recorded in an ADR.

## 4. Plan (`implementation-planning`)

**[PLAN.md](PLAN.md)** is presented for approval before any code changes.

## 5. Build (`tdd`)

Tests first: limits per key, 429 with headers, Redis outage behaviour (fail open, logged).

## 6. Review (`code-review`)

**[REVIEW.md](REVIEW.md)** finds one blocking issue (unauthenticated routes were not limited) and it is fixed before merge.
