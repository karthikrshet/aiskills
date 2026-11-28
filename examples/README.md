# Examples

Worked examples of what an agent produces when it follows AISkills. Each folder is a fictional
project with the real documents the skills create, filled in, so you can see the finished output
rather than an empty template.

| Example | Workflow | Documents produced |
|---|---|---|
| [rag-pipeline](rag-pipeline/) | `rag-development` | [SPEC](rag-pipeline/SPEC.md) · [ADR-0001](rag-pipeline/docs/adr/0001-use-pgvector.md) · [EVALUATION](rag-pipeline/EVALUATION.md) |
| [bug-fix](bug-fix/) | `bug-fixing` | [TEST_PLAN](bug-fix/TEST_PLAN.md) · [POSTMORTEM](bug-fix/POSTMORTEM.md) |
| [feature-addition](feature-addition/) | `feature-development` | [PLAN](feature-addition/PLAN.md) · [REVIEW](feature-addition/REVIEW.md) |

Every document here passes `aiskills check` (no unfilled placeholders), and CI keeps it that way.

**About the numbers.** These projects are fictional. Where a document shows a measured metric, it is
labelled as example data. Your own documents must only contain numbers you actually measured,
and `NOT MEASURED` everywhere else.

Create the same documents in your project:

```bash
aiskills new SPEC --title "Doc search"
aiskills new ADR --title "Use pgvector for retrieval"   # → docs/adr/0001-use-pgvector-for-retrieval.md
aiskills new EVALUATION
aiskills check SPEC.md docs/adr/*.md EVALUATION.md      # fails until every field is filled
```
