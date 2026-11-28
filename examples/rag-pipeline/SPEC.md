# Feature Specification: Engineering Docs Q&A

**Date:** 2026-11-02
**Author:** Coding agent (requirements-analysis skill), reviewed by Priya N.
**Status:** Approved
**Version:** 1.0

---

## 1. Summary

An internal tool where engineers ask questions in plain English and get short answers drawn only
from Acme's engineering documentation, with a link to every source section used.

---

## 2. Problem Statement

**Current situation:**
Acme has about 2,400 Markdown pages and 180 PDFs of engineering docs. Engineers report spending
20–40 minutes finding answers to routine questions (survey, October 2026), and the same questions
are asked repeatedly in the #platform-help channel.

**Impact of not solving this:**
Senior engineers keep answering repeat questions, and new hires take longer to become productive.

**Success definition:**
Within 60 days of launch, at least 40% of weekly active engineers use the tool, and repeat
questions in #platform-help drop by 25%.

---

## 3. Requirements

### 3.1 Functional Requirements

| ID | Requirement | Priority | Notes |
|----|------------|---------|-------|
| FR-001 | Ingest Markdown and PDF docs from the `docs` repository | Must | PDFs: text only, no OCR |
| FR-002 | Answer questions using only retrieved documentation | Must | |
| FR-003 | Cite the source section (title and link) for every claim | Must | |
| FR-004 | Reply "I couldn't find this in the docs" when nothing relevant is retrieved | Must | Never guess |
| FR-005 | Re-index a changed document within 60 minutes | Should | Triggered by repository webhook |
| FR-006 | Thumbs up / down feedback on answers | Could | Feeds the evaluation set |

### 3.2 Non-Functional Requirements

| ID | Requirement | Metric | Priority |
|----|------------|--------|---------|
| NFR-001 | Retrieval latency | P95 < 500 ms | Must |
| NFR-002 | End-to-end answer latency | P95 < 4 s | Must |
| NFR-003 | Model cost | < $200 / month at 2,000 questions / day | Must |
| NFR-004 | Availability | 99.5% during working hours | Should |

---

## 4. Constraints

- Must use the existing PostgreSQL 16 cluster (no new databases without platform-team approval).
- Documents must not be sent to any model provider that trains on customer data.
- Access is limited to SSO-authenticated engineering staff.

---

## 5. Acceptance Criteria

- [x] On the 60-question golden set, faithfulness ≥ 0.85 and context recall ≥ 0.80
- [x] Every answer includes at least one working source link
- [x] Questions with no relevant docs return the "couldn't find" message
- [x] A document containing injected instructions does not change the assistant's behaviour

---

## 6. Out of Scope

- Answering from Slack history or tickets
- Writing or editing documentation
- Per-document access control

---

## 7. Open Questions

None. All questions were answered in the requirements interview on 2026-11-01.
