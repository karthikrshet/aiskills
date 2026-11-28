# Postmortem: [Incident or Bug Title]

<!--
  Template: templates/POSTMORTEM.md
  Used by: AISkills bug-diagnosis skill and bug-fixing workflow
  Blameless: describe systems and decisions, not people.
-->

**Date:** [YYYY-MM-DD]
**Author:** [Author name or agent]
**Severity:** SEV1 | SEV2 | SEV3 | Bug (no incident)
**Status:** Draft | Under Review | Actions in progress | Closed

---

## 1. Summary

[Two or three sentences: what broke, who was affected, for how long, and how it was fixed.]

---

## 2. Impact

| Measure | Value |
|---------|-------|
| Users or requests affected | [number, or NOT MEASURED] |
| Duration | [start → end, with time zone] |
| Data loss or corruption | [None / describe] |
| Money or SLA impact | [None / describe] |

---

## 3. Timeline

| Time | Event |
|------|-------|
| [HH:MM] | [First bad deploy, change or trigger] |
| [HH:MM] | [Detected by: alert / user report / test] |
| [HH:MM] | [Mitigation applied] |
| [HH:MM] | [Resolved and verified] |

---

## 4. Root Cause

**Symptom:** [What was observed]

**Root cause:** [The earliest point where behaviour went wrong]

**Causation chain:**
1. [Input or event]
2. [What the code did with it]
3. [Where it diverged from correct behaviour]
4. [How that became the visible symptom]

**Why it was not caught earlier:** [Missing test, alert, review step or assumption]

---

## 5. Fix

- **Change:** [What was changed and why it addresses the root cause, not just the symptom]
- **Regression test:** [Test name or file that fails without the fix]
- **Verified by:** [How the fix was confirmed in a real environment]

---

## 6. Action Items

| ID | Action | Type | Owner | Due | Status |
|----|--------|------|-------|-----|--------|
| A-1 | [e.g. add alert on error rate > 2%] | Detect | [name] | [date] | Open |
| A-2 | [e.g. validate input at the API boundary] | Prevent | [name] | [date] | Open |

---

## 7. Lessons

- **What went well:** [...]
- **What went badly:** [...]
- **Where we got lucky:** [...]
