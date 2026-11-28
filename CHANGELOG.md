# Changelog

All notable changes to AISkills are documented here.

This project adheres to [Semantic Versioning](https://semver.org/).

---

## [0.2.0] — 2026-11-28

### Fixed

- **The installed package had no skills.** A normal (non-editable) install looked for `skills/` next to the code, so `list`, `search`, `info`, `install` and the MCP server found nothing outside a source checkout. The skill library, templates, workflows and adapters are now bundled into the wheel and sdist.
- **MCP `run_workflow` never worked in user projects.** It looked for `workflows/` inside the user's project instead of the library.
- **`init` copied AISkills' own `CONTEXT.md` into user projects.** It now writes a proper template with placeholders that `doctor` recognises.
- Install instructions pointed at `pip install aiskills`, which is not on PyPI. All docs and CLI messages now use the GitHub source.
- Adapter guides used `cp -r skills/*`, which produced nested folders agents cannot read.
- The RAG example showed evaluation scores without saying they were example data, against the project's own evaluation-honesty rule.
- Packaging used the deprecated license table; now an SPDX expression.

### Added

- `aiskills install <agent>` for Claude Code, Codex, Cursor, Gemini CLI, GitHub Copilot, the shared `.agents/skills` folder, or `all`; project or `--global` scope; `--skill`, `--dry-run`, `--force`.
- Skills are written in the portable Agent Skills format, with linked templates copied alongside.
- `aiskills uninstall` (removes only what it installed) and `aiskills status` (shows outdated and locally edited skills).
- `aiskills init --agent …` to set up a project in one command.
- `aiskills show`, `aiskills workflow`, `aiskills templates` and `aiskills new` (create SPEC/ADR/DESIGN … documents).
- `--json` output for `list`, `search`, `info`, `status`, `workflow` and `templates`; `--category` and `--risk` filters for `list`; "did you mean" suggestions.
- MCP tools `list_workflows`, `get_workflow` and `get_template`.
- `doctor` checks whether skills are installed for an agent and up to date.
- Five new templates: `PLAN`, `TEST_PLAN`, `RUNBOOK`, `POSTMORTEM` and `HANDOFF` (12 in total), each linked from the skill that produces it. `CONTEXT.md` is now a template too.
- `aiskills new` fills in today's date and `--title`, and numbers ADRs automatically (`docs/adr/0001-…`).
- `aiskills check` reports unfilled `[placeholders]` and leftover template instructions in documents, with line numbers; exits non-zero for CI.
- `aiskills validate` now checks the whole library: related skills, template links and workflow stages must all exist. `--strict` turns warnings into errors.
- Worked examples with finished documents for a RAG pipeline, a bug fix and a feature.

### Security

- Atomic writes, symlink refusal, path-containment checks for every write, strict skill-name validation, a size limit for skill files, and a manifest that cannot be used to delete files outside its folder.
- MCP `validate_skills` and `check_doctor` refuse paths outside the project or library.

### Repository rules

- CI now enforces 85% coverage, runs on Python 3.10–3.13 plus Windows and macOS, and smoke-tests the built wheel from an empty project.
- Added CODEOWNERS, a pull request checklist, issue forms and a pre-commit configuration.
- Test suite grew from 84 to 204 tests, including link checks for every Markdown file and completeness checks for every example.

---

## Hardening released in 0.2.0

### Changed

- Hardened skill discovery: malformed and duplicate skill definitions are now reported instead of silently ignored.
- Added dependency auditing, Dependabot configuration, immutable GitHub Action references, and an enforced repository-health CI check.
- Added a release-readiness gate and completed the repository context document.
- Corrected the documented canonical skill count to 22 and the vulnerability-reporting instructions.

---

## [0.1.0] — 2026-08-21

**Status:** Alpha

### Added

#### Core
- Canonical skill specification (`docs/SKILL_SPEC.md`) defining the YAML frontmatter schema and required Markdown sections
- Architecture documentation (`docs/architecture.md`)
- Research and design rationale (`docs/research.md`)
- `AGENTS.md` — instructions for AI coding agents on using AISkills
- `CONTEXT.md` — template for repositories to define project context

#### Skills (14 initial)
- `repository-discovery` — systematic codebase exploration before changes
- `requirements-analysis` — structured analysis of ambiguous requirements
- `requirement-clarification` — detect and resolve requirement ambiguities
- `architecture-design` — system architecture with documented trade-offs
- `implementation-planning` — safe, reviewable implementation plans
- `tdd` — test-driven development workflow for AI agents
- `bug-diagnosis` — systematic bug diagnosis and root cause analysis
- `code-review` — structured code review (correctness, security, performance)
- `agent-design` — single and multi-agent system design
- `rag-architecture` — end-to-end RAG system design
- `rag-evaluation` — RAG evaluation using faithfulness, relevancy, context metrics
- `context-engineering` — context discovery, selection, compression, budgeting
- `ai-security-review` — AI security audit grounded in OWASP GenAI LLM Top 10
- `production-readiness` — pre-production checklist for AI systems

#### Workflows (6)
- `feature-development` — discovery through production
- `bug-fixing` — diagnosis, fix, regression test
- `agent-development` — goal through production
- `rag-development` — ingestion through production monitoring
- `production-readiness` — pre-production gate
- `security-review` — AI security review

#### Templates (7)
- `SPEC.md`, `ADR.md`, `DESIGN.md`, `EVALUATION.md`, `SECURITY.md`, `PRD.md`, `REVIEW.md`

#### CLI (`aiskills`)
- `aiskills init` — initialize AISkills in a repository
- `aiskills list` — list all available skills
- `aiskills search <query>` — search skills by keyword
- `aiskills info <skill>` — display skill metadata
- `aiskills validate` — validate all skills against the schema
- `aiskills doctor` — repository health checks

#### Adapters (v0.1 integration guides)
- Claude Code, Gemini CLI, OpenAI Codex, Cursor, Generic

#### Infrastructure
- GitHub Actions CI (tests, lint, skill validation)
- Pytest test suite (schema validation, CLI, validator)
- `pyproject.toml` for `pip install aiskills`

---

## Versioning Notes

| Label | Meaning |
|-------|---------|
| `experimental` | Concept only, subject to complete redesign |
| `alpha` | Working but API/format may change |
| `beta` | Stable API, undergoing community testing |
| `stable` | Validated by community use |

Current status of all v0.1.0 skills: **alpha**

[0.2.0]: https://github.com/karthikrshet/aiskills/compare/v0.1.0...v0.2.0
[0.1.0]: https://github.com/karthikrshet/aiskills/releases/tag/v0.1.0
