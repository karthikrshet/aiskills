# Implementation Plan: [Feature or Change Name]

<!--
  Template: templates/PLAN.md
  Used by: AISkills implementation-planning and task-decomposition skills
  No code is written until a human approves this plan.
-->

**Date:** [YYYY-MM-DD]
**Author:** [Author name or agent]
**Spec:** [Link to SPEC.md]
**Design:** [Link to DESIGN.md / ADR]
**Status:** Draft | Awaiting approval | Approved | In progress | Done

---

## 1. Change Inventory

| Area | Files or components | Type of change |
|------|---------------------|----------------|
| [e.g. API] | [src/api/search.py] | [New endpoint] |
| [e.g. Database] | [migrations/0012_add_chunks.sql] | [New table] ⚠️ |

⚠️ marks changes that need explicit approval (migrations, config, auth, deletions).

---

## 2. Steps

Each step is small enough to review on its own and leaves the system working.

### Step 1: [Name]

- **What:** [description]
- **Files:** [list]
- **Validation:** [the test or check that proves this step works]
- **Reversible:** Yes / No — [how to undo]

### Step 2: [Name]

- **What:**
- **Files:**
- **Validation:**
- **Reversible:**

---

## 3. Approval Gates

| Before step | What needs approval | Approved by | Date |
|-------------|---------------------|-------------|------|
| [3] | [Run database migration in staging] | | |

---

## 4. Risks

| Risk | Likelihood | Impact | Mitigation |
|------|-----------|--------|------------|
| [e.g. migration locks a large table] | [Low/Med/High] | [Low/Med/High] | [run off-peak; batch the backfill] |

---

## 5. Definition of Done

- [ ] All steps complete and validated
- [ ] Tests pass (see TEST_PLAN.md)
- [ ] Code reviewed (see REVIEW.md)
- [ ] Docs and CHANGELOG updated
