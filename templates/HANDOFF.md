# Session Handoff: [Task Name]

<!--
  Template: templates/HANDOFF.md
  Used by: AISkills session-handoff skill
  Goal: a new agent or engineer can continue in under five minutes without re-reading the chat.
-->

**Date:** [YYYY-MM-DD HH:MM]
**Branch:** [branch name]
**Last commit:** [hash and message]

---

## 1. Goal

[What we are trying to achieve, in one or two sentences. Link the spec or issue.]

## 2. Done

- [x] [Completed step, with the file or commit that proves it]

## 3. In Progress

- [ ] [The step that was being worked on, and exactly where it stopped]

## 4. Next Steps

1. [The very next action, specific enough to start immediately]
2. [...]

## 5. Decisions Made

| Decision | Why | Where recorded |
|----------|-----|----------------|
| [e.g. use pgvector, not a new vector DB] | [reason] | [ADR link] |

## 6. Open Questions and Blockers

- [Question for the human, or a blocker with what is needed to clear it]

## 7. Gotchas

- [Anything surprising: flaky test, env quirk, file that must not be touched]

## 8. Resume Prompt

```text
Read HANDOFF.md, AGENTS.md and CONTEXT.md. Continue from "Next Steps" step 1.
Do not redo work listed under "Done". Ask before changing anything under "Decisions Made".
```
