## What does this change?

<!-- One or two sentences. Link the issue if there is one. -->

## Type

- [ ] New skill
- [ ] Skill improvement
- [ ] CLI / MCP change
- [ ] Docs only

## Checklist

- [ ] `pytest` passes and coverage stays at or above 85%
- [ ] `ruff check cli tests` and `ruff format --check cli tests` pass
- [ ] `aiskills validate` passes (all skills follow `docs/SKILL_SPEC.md`)
- [ ] New CLI behaviour has tests
- [ ] No secrets, tokens or personal data in the diff
- [ ] Anything that writes files stays inside the project and never overwrites user edits
- [ ] README / CHANGELOG updated if users will notice the change
