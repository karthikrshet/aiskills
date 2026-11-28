# Runbook: [Service or AI Feature Name]

<!--
  Template: templates/RUNBOOK.md
  Used by: AISkills production-readiness skill
  Written for the person on call at 3 AM: short steps, exact commands, no guessing.
-->

**Owner:** [Team or person]
**Last reviewed:** [YYYY-MM-DD]
**Dashboards:** [links]
**Escalation:** [who to page, and when]

---

## 1. What This Service Does

[One paragraph. Include upstream callers and downstream dependencies (databases, model providers, queues).]

---

## 2. Health Signals

| Signal | Normal | Alert when | Where to look |
|--------|--------|-----------|---------------|
| Error rate | [< 0.5%] | [> 2% for 5 min] | [dashboard link] |
| P95 latency | [< 1.5 s] | [> 4 s for 10 min] | [dashboard link] |
| LLM cost per hour | [≈ $X] | [> 2× normal] | [billing dashboard] |
| Model provider errors (429/5xx) | [< 1%] | [> 5%] | [logs query] |

---

## 3. Common Problems

### 3.1 [e.g. Model provider is rate limiting or down]

**Symptoms:** [what alerts fire, what users see]

**Check:**
```bash
[exact command or query]
```

**Fix:**
1. [e.g. switch to the fallback model: set FEATURE_MODEL=fallback]
2. [verify: error rate back under 0.5%]

⚠️ **Requires approval:** [any step that touches production data or config]

### 3.2 [e.g. Answers are wrong or hallucinated]

**Check:** [retrieval logs, recent index or prompt changes]

**Fix:** [roll back the prompt or index version; disable the feature flag]

---

## 4. Rollback

```bash
[exact rollback command]
```

- Expected time to roll back: [minutes]
- How to confirm it worked: [signal]

---

## 5. Kill Switch

[How to turn the AI feature off without a deploy, and what users see when it is off.]

---

## 6. After an Incident

Write a postmortem with `aiskills new POSTMORTEM` within [2 working days].
