# Architecture Decision Record: Use pgvector for retrieval

**ADR-0001**
**Date:** 2026-11-03
**Author:** Coding agent (architecture-design skill), approved by Priya N.
**Status:** Accepted

---

## Context

The docs Q&A feature (SPEC v1.0) needs vector search over roughly 2,600 documents, which becomes
about 45,000 chunks after section-aware chunking. Requirements in tension:

- Retrieval P95 under 500 ms (NFR-001)
- No new databases without platform-team approval (constraint)
- Hybrid search: exact terms such as error codes and service names must match, not just meaning

PostgreSQL 16 with the `pgvector` extension is already running for the recommendations feature.

---

## Decision

We will store embeddings in the existing PostgreSQL cluster using `pgvector` with an HNSW index,
and combine vector similarity with PostgreSQL full-text search using reciprocal rank fusion.

---

## Rationale

- 45,000 vectors is far below the scale where a dedicated vector database pays off.
- Full-text search in the same database gives hybrid retrieval in a single query, with no second system to keep in sync.
- Backups, access control and monitoring already exist for this cluster.
- No new vendor review or data-processing agreement is needed.

---

## Alternatives Considered

| Option | Why not chosen |
|--------|----------------|
| Managed vector database | New vendor and data-processing review; second system to sync; not needed at this scale |
| In-memory FAISS index in the API process | Lost on restart, has to be rebuilt per replica, no keyword search |
| Keyword search only (PostgreSQL FTS) | Misses paraphrased questions ("how do I roll back" vs "revert a deploy") |

---

## Consequences

**Positive:** no new infrastructure; one query for hybrid search; existing backups and access control apply.

**Negative:** heavy re-indexing competes with the recommendations workload for database CPU.

**Mitigation:** run re-indexing in batches of 500 chunks with a 2-second pause, outside 10:00–18:00 IST.

**Revisit when:** the corpus exceeds 1 million chunks, or retrieval P95 goes over 500 ms in production.
