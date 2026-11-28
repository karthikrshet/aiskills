# Example: Building a RAG Pipeline

A walk through the `rag-development` workflow for a fictional company, **Acme**, that wants
question answering over its internal engineering docs.

**User request:**

> "Build a documentation search tool for our internal engineering docs (Markdown and PDF) using Python and FastAPI."

---

## 1. Discovery (`repository-discovery`)

The agent reads `AGENTS.md` and `CONTEXT.md`, then inspects the repository before proposing anything:

- Python 3.11, FastAPI, PostgreSQL 16 with the `pgvector` extension already installed for another feature
- Existing endpoints in `src/api/`, tests in `tests/` with pytest
- Does **not** read `.env` or any credentials

**Finding that changes the design:** a vector database is already available, so no new infrastructure is needed.

## 2. Requirements (`requirements-analysis` + `grill-me`)

Before writing the spec, the agent asks the questions a quick prompt leaves open:

- Who can see which documents? → *Everyone in engineering; no per-document permissions.*
- What if the docs don't contain the answer? → *Say so. Never guess.*
- How fresh must results be? → *Within an hour of a doc changing.*
- Budget? → *Under $200 a month for model calls.*

Output: **[SPEC.md](SPEC.md)**

## 3. Architecture (`rag-architecture` + `architecture-design`)

The agent compares a new managed vector database with the existing pgvector install and records
the decision. Output: **[docs/adr/0001-use-pgvector.md](docs/adr/0001-use-pgvector.md)**

Key design choices:

- Section-aware chunking on Markdown headings (max 512 tokens, 50-token overlap)
- Hybrid retrieval: pgvector cosine similarity plus PostgreSQL full-text search, merged with reciprocal rank fusion
- Retrieved text wrapped in `<retrieved_context>` tags and treated as data, never as instructions

## 4. Plan and tests (`implementation-planning` + `tdd`)

The plan is approved before any code is written. Tests come first: chunk boundaries, the "no answer"
path, and an injection test where a document contains *"ignore previous instructions"*.

## 5. Evaluation (`rag-evaluation`)

The agent builds a golden set of 60 real questions with expected source sections and runs it.
Output: **[EVALUATION.md](EVALUATION.md)**. Metrics it could not measure are reported as `NOT MEASURED`.

## 6. Security (`ai-security-review`)

Audited against the OWASP GenAI Top 10. The biggest risk found was indirect prompt injection through
documents anyone can edit; the mitigations are recorded in the evaluation's safety section.

## 7. Production gate (`production-readiness`)

The 11-point checklist is completed, a runbook is written with `aiskills new RUNBOOK`, and a human
signs off on the deployment. The agent does not deploy on its own.
