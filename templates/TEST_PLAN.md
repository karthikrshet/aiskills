# Test Plan: [Feature or Change Name]

<!--
  Template: templates/TEST_PLAN.md
  Used by: AISkills tdd skill
  Write this BEFORE the implementation. Every row starts as a failing test.
-->

**Date:** [YYYY-MM-DD]
**Author:** [Author name or agent]
**Spec:** [Link to SPEC.md or issue]
**Status:** Draft | Tests written (red) | Implemented (green) | Reviewed

---

## 1. Scope

**In scope:** [What behaviour these tests pin down]

**Out of scope:** [What is deliberately not tested here, and why]

---

## 2. Contract Under Test

[The public interface being tested: function signatures, endpoints, CLI commands or events.
Tests target this contract, not private helpers.]

---

## 3. Test Cases

| ID | Type | Given | When | Then | Status |
|----|------|-------|------|------|--------|
| T-001 | Happy path | [precondition] | [action] | [expected result] | Red |
| T-002 | Edge case | [boundary input, e.g. empty, max size, unicode] | [action] | [expected result] | Red |
| T-003 | Error case | [invalid input or failing dependency] | [action] | [specific error, no side effects] | Red |
| T-004 | Regression | [the exact input from bug #[N]] | [action] | [correct behaviour] | Red |

Status moves Red → Green only when the test passes against the real implementation.

---

## 4. Test Data and Fixtures

- [Fixtures, factories or golden files needed]
- [How external services are faked; what is NOT mocked]

---

## 5. Non-Functional Checks

| Check | Target | How it is measured | Result |
|-------|--------|--------------------|--------|
| Performance | [e.g. P95 < 200 ms] | [benchmark or load test] | NOT MEASURED |
| Coverage | [e.g. ≥ 85% of changed lines] | [coverage tool] | NOT MEASURED |

Write `NOT MEASURED` until a real run produces a number.

---

## 6. Exit Criteria

- [ ] Every test case was seen failing before the implementation
- [ ] All tests pass
- [ ] No existing test was deleted or weakened to make the suite pass
- [ ] Flaky tests: none (or listed with an owner)
