# AISkills

**Engineering discipline for AI coding agents.** 22 open-source skills that make Claude Code, Codex, Cursor, Gemini CLI and Copilot work like a careful senior engineer: requirements before code, tests before features, evaluations before launch, human approval before anything risky.

[![CI](https://github.com/karthikrshet/aiskills/actions/workflows/ci.yml/badge.svg)](https://github.com/karthikrshet/aiskills/actions/workflows/ci.yml)
[![Validate Skills](https://github.com/karthikrshet/aiskills/actions/workflows/validate-skills.yml/badge.svg)](https://github.com/karthikrshet/aiskills/actions/workflows/validate-skills.yml)
[![Tests](https://img.shields.io/badge/tests-204_passing-brightgreen.svg)](tests/)
[![Python](https://img.shields.io/badge/python-3.10%20%E2%80%93%203.13-blue.svg)](pyproject.toml)
[![License](https://img.shields.io/badge/license-Apache%202.0-blue.svg)](LICENSE)
[![Version](https://img.shields.io/badge/version-0.2.0--alpha-orange.svg)](CHANGELOG.md)

```bash
pipx install "git+https://github.com/karthikrshet/aiskills"
cd your-project
aiskills init --agent claude-code
```

That's it. Your agent now has 22 engineering skills, an `AGENTS.md` with safety rules, and a `CONTEXT.md` to describe your project.

---

## Contents

- [Why AISkills](#why-aiskills)
- [Quick start](#quick-start)
- [Supported agents](#supported-agents)
- [What's inside](#whats-inside)
- [Commands](#commands)
- [MCP server](#mcp-server)
- [Safety rules](#safety-rules)
- [Writing a skill](#writing-a-skill)
- [Development](#development)
- [Troubleshooting](#troubleshooting)
- [Roadmap](#roadmap)

---

## Why AISkills

Coding agents are fast executors but inconsistent engineers. Ask one to "build a RAG app for our docs" and it usually:

- writes code before understanding what you want,
- ignores the stack you already have and invents its own architecture,
- skips tests, security review and evaluation,
- reports "done" without measuring anything.

The model is not the problem. Nobody gave it a process. AISkills is that process, written in the open `SKILL.md` format that every major coding agent now reads:

```text
LLM          = the brain      (reasoning, language, code generation)
Coding agent = the worker     (files, commands, IDE tools)
AISkills     = the discipline (requirements → design → TDD → evaluation → security → production)
```

**The same request, with and without AISkills:**

```text
"Build a document Q&A RAG app for our internal docs."

Without AISkills:  writes boilerplate with whatever library it remembers.

With AISkills:
  1. requirements-analysis   → SPEC.md (requirements, latency SLOs, cost budget)
  2. repository-discovery    → finds PostgreSQL + pgvector and FastAPI already in use
  3. rag-architecture        → DESIGN.md + ADR.md (chunking, embeddings, hybrid search)
  4. implementation-planning → small, ordered steps, approved by you
  5. tdd                     → failing tests first
  6. rag-evaluation          → EVALUATION.md (faithfulness, relevancy, context precision)
  7. ai-security-review      → SECURITY.md (OWASP GenAI Top 10, prompt injection)
  8. production-readiness    → 11-point pre-deploy check
```

---

## Quick start

### 1. Install the CLI

AISkills is installed from GitHub (it is not on PyPI yet, so do **not** run `pip install aiskills`).

```bash
# Recommended: an isolated command-line tool
pipx install "git+https://github.com/karthikrshet/aiskills"

# or with uv
uv tool install "git+https://github.com/karthikrshet/aiskills"

# or with pip (inside a virtual environment)
pip install "git+https://github.com/karthikrshet/aiskills"

# with the MCP server
pipx install "aiskills[mcp] @ git+https://github.com/karthikrshet/aiskills"
```

Check it works:

```bash
aiskills --version      # aiskills, version 0.2.0
aiskills list           # 22 skills
```

### 2. Set up your project

```bash
cd your-project
aiskills init --agent claude-code     # or codex, cursor, gemini, copilot, agents, all
```

This creates:

| File | Purpose |
|---|---|
| `AGENTS.md` | Rules every agent reads first: approval gates, workflow order, which skill for which task |
| `CONTEXT.md` | Your project's purpose, architecture and constraints. Fill in the `[bracketed]` lines |
| `.claude/skills/<skill>/SKILL.md` | The 22 skills, where your agent looks for them |

Existing files are never overwritten.

### 3. Check and commit

```bash
aiskills doctor          # checks AGENTS.md, CONTEXT.md and installed skills
git add AGENTS.md CONTEXT.md .claude/skills
git commit -m "Add AISkills"
```

Commit the skill folders so everyone on your team (and CI agents) gets the same skills.

### 4. Use it

Just work as usual. Agents pick a skill when your request matches its description. You can also ask for one by name:

```text
Use the grill-me skill before we start on the OAuth feature.
Follow the bug-diagnosis skill for this failing test.
Run the rag-evaluation skill on our search pipeline.
```

---

## Supported agents

Every agent below reads the same folder-per-skill layout. Only the location differs, and `aiskills install` handles it.

| Agent | Command | Project folder | Global folder (`--global`) |
|---|---|---|---|
| Claude Code | `aiskills install claude-code` | `.claude/skills/` | `~/.claude/skills/` |
| OpenAI Codex | `aiskills install codex` | `.agents/skills/` | `~/.codex/skills/` |
| Cursor | `aiskills install cursor` | `.cursor/skills/` | `~/.cursor/skills/` |
| Gemini CLI | `aiskills install gemini` | `.gemini/skills/` | `~/.gemini/skills/` |
| GitHub Copilot | `aiskills install copilot` | `.github/skills/` | `~/.copilot/skills/` |
| Shared folder (Codex, Cursor, Gemini CLI, Amp, OpenCode …) | `aiskills install agents` | `.agents/skills/` | `~/.agents/skills/` |
| Claude Code + shared folder + Gemini CLI | `aiskills install all` | all three | all three |
| Any other agent or chat | `aiskills show <skill>` and paste | | |
| MCP clients (Claude Desktop, Cursor, Zed, Cline …) | `aiskills mcp` | | |

Agent guides: [Claude Code](adapters/claude-code/README.md) · [Codex](adapters/codex/README.md) · [Cursor](adapters/cursor/README.md) · [Gemini CLI](adapters/gemini/README.md) · [Any agent](adapters/generic/README.md) · [MCP](adapters/mcp/README.md)

**What install writes.** Each skill is converted to the portable Agent Skills format: `name` and a one-line `description` (what agents use to pick a skill), with AISkills fields such as risk, category and tags moved under `metadata`. Templates a skill links to are copied into `<skill>/templates/`, so the links work inside your project. Run `aiskills show <skill> --portable` to see exactly what gets written.

---

## What's inside

### 22 skills

**Software engineering (15)**

| Skill | What it makes the agent do | Risk |
|---|---|---|
| [`repository-discovery`](skills/discovery/repository-discovery/SKILL.md) | Ground agent context in existing codebase patterns before touching code | Low |
| [`requirements-analysis`](skills/requirements/requirements-analysis/SKILL.md) | Transform ambiguous requests into structured, testable specifications | Low |
| [`requirement-clarification`](skills/requirements/requirement-clarification/SKILL.md) | Formulate targeted questions to resolve blocking ambiguities | Low |
| [`grill-me`](skills/requirements/grill-me/SKILL.md) | Interactive requirements interview to uncover hidden edge cases | Low |
| [`grill-with-docs`](skills/requirements/grill-with-docs/SKILL.md) | Build ubiquitous domain language, update `CONTEXT.md`, and draft ADRs | Low |
| [`triage`](skills/requirements/triage/SKILL.md) | Systematically categorize, prioritize, and label issues and bug reports | Low |
| [`architecture-design`](skills/architecture/architecture-design/SKILL.md) | System design with explicit trade-offs and Architecture Decision Records (ADRs) | Medium |
| [`rapid-prototyping`](skills/architecture/rapid-prototyping/SKILL.md) | Time-boxed disposable spikes and exploratory feasibility prototypes | Low |
| [`implementation-planning`](skills/implementation/implementation-planning/SKILL.md) | Ordered, step-by-step implementation plans with risk mitigation | Medium |
| [`task-decomposition`](skills/implementation/task-decomposition/SKILL.md) | Slice features and PRDs into atomic, independently verifiable tickets | Low |
| [`tdd`](skills/testing/tdd/SKILL.md) | Test-driven development workflow (write failing tests first) | Low |
| [`bug-diagnosis`](skills/debugging/bug-diagnosis/SKILL.md) | Systematic root-cause isolation before attempting code fixes | Low |
| [`code-review`](skills/code-review/code-review/SKILL.md) | Multi-dimensional review (correctness, security, performance, maintainability) | Low |
| [`session-handoff`](skills/documentation/session-handoff/SKILL.md) | Compress session state into structured handoff notes for continuity | Low |
| [`git-guardrails`](skills/security/git-guardrails/SKILL.md) | Enforce safety boundaries on git commands and prevent secret leaks | High |

**AI engineering (7)**

| Skill | What it makes the agent do | Risk |
|---|---|---|
| [`agent-design`](skills/ai/agent-design/agent-design/SKILL.md) | Design single/multi-agent boundaries, tool permissions, memory, and guardrails | Medium |
| [`rag-architecture`](skills/ai/rag/rag-architecture/SKILL.md) | End-to-end RAG architecture (chunking, embeddings, hybrid search, context assembly) | Medium |
| [`rag-evaluation`](skills/ai/evaluation/rag-evaluation/SKILL.md) | Measure faithfulness, relevancy, context precision/recall, and hallucination | Low |
| [`context-engineering`](skills/ai/context-engineering/context-engineering/SKILL.md) | Token budgeting, context compression, prioritization, and injection detection | Low |
| [`concise-mode`](skills/ai/context-engineering/concise-mode/SKILL.md) | Zero-filler, high-density communication to conserve token budget | Low |
| [`ai-security-review`](skills/ai/ai-security/ai-security-review/SKILL.md) | Security audit grounded in OWASP GenAI LLM Top 10 (2026) | Low |
| [`production-readiness`](skills/ai/production-ai/production-readiness/SKILL.md) | Pre-deploy gating for model abstraction, cost SLOs, latency, and rollbacks | High |

Browse them from the terminal:

```bash
aiskills list                       # all skills
aiskills list --risk high           # filter by risk or --category ai/rag
aiskills search "prompt injection"  # ranked search over names, tags and descriptions
aiskills info rag-evaluation        # metadata and related skills
aiskills show rag-evaluation        # the full skill
```

The favourite: **`grill-me`**. Before building anything, the agent interviews you about edge cases, permissions and failure modes until it understands what you actually want. The most expensive bug is building the wrong thing.

### 6 workflows

Pipelines that chain several skills for a whole job:

| Workflow | Use it for |
|---|---|
| [`feature-development`](workflows/feature-development/README.md) | A new feature, from discovery to release |
| [`bug-fixing`](workflows/bug-fixing/README.md) | Reproduce, find the root cause, write a regression test, fix |
| [`rag-development`](workflows/rag-development/README.md) | A RAG system, from use case to production monitoring |
| [`agent-development`](workflows/agent-development/README.md) | An AI agent: boundaries, tools, guardrails, evaluation |
| [`security-review`](workflows/security-review/README.md) | An AI security audit |
| [`production-readiness`](workflows/production-readiness/README.md) | The mandatory pre-deploy checklist |

```bash
aiskills workflow                 # list them
aiskills workflow bug-fixing      # print one (paste it to your agent)
```

### 12 document templates

The documents skills produce. `aiskills new` fills in today's date and your title; `aiskills check` tells you what is still unfilled.

| Template | Produced by | For |
|---|---|---|
| [`SPEC`](templates/SPEC.md) | `requirements-analysis` | Requirements, constraints, acceptance criteria |
| [`PRD`](templates/PRD.md) | `requirements-analysis` | Product-level initiatives spanning several features |
| [`DESIGN`](templates/DESIGN.md) | `architecture-design`, `rag-architecture` | System design with an AI/LLM section |
| [`ADR`](templates/ADR.md) | `architecture-design` | One decision, its alternatives and trade-offs (numbered `docs/adr/0001-…`) |
| [`PLAN`](templates/PLAN.md) | `implementation-planning` | Ordered, reversible steps with approval gates |
| [`TEST_PLAN`](templates/TEST_PLAN.md) | `tdd` | Test cases written before the code |
| [`REVIEW`](templates/REVIEW.md) | `code-review` | Findings by severity |
| [`EVALUATION`](templates/EVALUATION.md) | `rag-evaluation` | Measured metrics, `NOT MEASURED` for the rest |
| [`SECURITY`](templates/SECURITY.md) | `ai-security-review` | OWASP GenAI Top 10 audit |
| [`RUNBOOK`](templates/RUNBOOK.md) | `production-readiness` | Health signals, rollback, kill switch |
| [`POSTMORTEM`](templates/POSTMORTEM.md) | `bug-diagnosis` | Blameless incident write-up and actions |
| [`HANDOFF`](templates/HANDOFF.md) | `session-handoff` | Let another agent or engineer continue in five minutes |

```bash
aiskills templates                                  # list them
aiskills new SPEC --title "Doc search"              # ./SPEC.md, date and title filled
aiskills new ADR --title "Use pgvector"             # docs/adr/0001-use-pgvector.md (auto-numbered)
aiskills new POSTMORTEM --out docs/                 # docs/POSTMORTEM.md
aiskills check SPEC.md docs/adr/*.md                # fails until every [bracketed] field is filled
```

### Worked examples

[`examples/`](examples/) shows finished documents for three fictional projects, so you can see what good output looks like:

| Example | Documents |
|---|---|
| [RAG pipeline](examples/rag-pipeline/) | [SPEC](examples/rag-pipeline/SPEC.md), [ADR](examples/rag-pipeline/docs/adr/0001-use-pgvector.md), [EVALUATION](examples/rag-pipeline/EVALUATION.md) |
| [Bug fix](examples/bug-fix/) | [TEST_PLAN](examples/bug-fix/TEST_PLAN.md), [POSTMORTEM](examples/bug-fix/POSTMORTEM.md) |
| [Feature](examples/feature-addition/) | [PLAN](examples/feature-addition/PLAN.md), [REVIEW](examples/feature-addition/REVIEW.md) |

---

## Commands

| Command | What it does |
|---|---|
| `aiskills init [--agent AGENT]` | Create `AGENTS.md` and `CONTEXT.md`; with `--agent`, also install skills |
| `aiskills install AGENT` | Install or update skills for an agent. Options: `--skill NAME` (repeatable), `--global`, `--dry-run`, `--force` |
| `aiskills uninstall AGENT` | Remove the skills AISkills installed (asks first; `-y` to skip). Never touches other files |
| `aiskills status [--global]` | Show installed skills per agent and whether updates are available |
| `aiskills list` | List skills. Options: `--category`, `--risk`, `--json` |
| `aiskills search QUERY` | Ranked search. `--json` for scripts |
| `aiskills info SKILL` | Skill metadata and related skills. `--json` for scripts |
| `aiskills show SKILL` | Print the full `SKILL.md`. `--portable` prints the installed format |
| `aiskills workflow [NAME]` | List workflows or print one |
| `aiskills templates` | List document templates |
| `aiskills new TEMPLATE` | Create a document from a template with the date filled in. `--title`, `--out PATH`, `--force`; ADRs are auto-numbered |
| `aiskills check FILE…` | Report unfilled `[placeholders]` in documents (exits non-zero, so it works in CI) |
| `aiskills validate [--strict]` | Check every skill against the spec, and that related skills, template links and workflow stages all exist |
| `aiskills doctor` | Check the project: `AGENTS.md`, `CONTEXT.md`, installed skills, suspicious content |
| `aiskills mcp` | Run the MCP server (`--transport stdio`, `sse` or `streamable-http`) |

Every command has `--help`. Commands that fail exit with a non-zero code, so they are safe to use in CI.

---

## MCP server

The MCP server gives any MCP client live access to the whole library, without copying files.

```bash
pipx install "aiskills[mcp] @ git+https://github.com/karthikrshet/aiskills"
```

**Claude Code**

```bash
claude mcp add aiskills -- aiskills mcp
```

**Claude Desktop, Cursor, Windsurf, Zed, Cline** (`mcpServers` in the client's config file)

```json
{
  "mcpServers": {
    "aiskills": { "command": "aiskills", "args": ["mcp"] }
  }
}
```

| Type | Available |
|---|---|
| Tools | `list_skills`, `get_skill`, `search_skills`, `list_workflows`, `get_workflow`, `get_template`, `validate_skills`, `check_doctor` |
| Resources | `skills://list`, `skill://{name}`, `context://current` (your `CONTEXT.md`) |
| Prompts | `activate(skill_name, task_description)`, `run_workflow(workflow_name)` |

The server only reads files. `validate_skills` and `check_doctor` refuse paths outside your project or the library, even if a model asks for them. Full guide: [adapters/mcp/README.md](adapters/mcp/README.md).

---

## Safety rules

### What the CLI guarantees

AISkills writes files into your repository, so it is built not to surprise you:

| Rule | How it is enforced |
|---|---|
| Never overwrite your work | `init` skips existing files. `new` refuses to overwrite without `--force`. `install` keeps any skill you edited unless you pass `--force` |
| Only remove what it added | A manifest (`.aiskills-manifest.json`) records every file `install` wrote; `uninstall` deletes only those, and asks first |
| Stay inside your project | Project installs and `new --out` refuse paths outside the current project (`../` and absolute paths are rejected) |
| Never follow symlinks out | Writes through a symlink are refused; skill files that are symlinks pointing outside the library are ignored |
| Never leave half-written files | Every write goes to a temp file and is atomically renamed into place |
| Treat input as untrusted | Skill names must be plain slugs (`a-z`, `0-9`, `-`); oversized or malformed skill files are skipped; a tampered manifest cannot point outside its folder |
| Preview first | `install` and `uninstall` support `--dry-run` |
| No network, no telemetry | The CLI and MCP server only read and write local files |

### What the skills make agents do

Every skill follows a three-tier approval model:

| Tier | When | The agent must |
|---|---|---|
| Inform | Low-risk findings | Report and continue |
| Consult | Ambiguous requirements, design alternatives | Ask targeted questions and wait |
| Approve | Destructive or irreversible actions | Stop. Get explicit approval |

An agent following AISkills never does these without your explicit approval: deleting files, changing production configuration, touching credentials or secrets, pushing commits or publishing releases, or running destructive database migrations. The `git-guardrails` skill blocks force-pushes and secret leaks.

**Evaluation honesty.** If a metric was not measured on real data, the agent reports `NOT MEASURED`. It never estimates or invents scores.

**AI security.** `ai-security-review` audits against the OWASP GenAI Top 10: prompt injection, sensitive data disclosure, supply chain, data poisoning, improper output handling, excessive agency, system prompt leakage, vector weaknesses, misinformation and unbounded consumption.

`aiskills doctor` also scans skill files for prompt-injection patterns ("ignore previous instructions", "disable guardrails" …) before you trust a third-party skill.

---

## Writing a skill

1. Create `skills/<category>/<skill-name>/SKILL.md`.
2. Add frontmatter:

   ```yaml
   ---
   name: api-contract-review
   description: |
     Use this skill to … Activates when …
   version: "0.1.0"
   category: code-review
   tags: [api, contracts]
   risk: low            # low | medium | high
   status: alpha        # experimental | alpha | beta | stable
   related-skills: [code-review]
   ---
   ```

3. Write the 13 required sections: Purpose, When to Use, When Not to Use, Inputs, Preconditions, Workflow, Decision Points, Safety Constraints, Expected Output, Validation, Failure Handling, Examples, Related Skills.
4. Run `aiskills validate` and `pytest`.

The `description` matters most: agents read only the name and description to decide when to load a skill. Say what it does **and** when to use it. Full spec: [docs/SKILL_SPEC.md](docs/SKILL_SPEC.md) · guide: [docs/skill-authoring.md](docs/skill-authoring.md).

---

## Development

```bash
git clone https://github.com/karthikrshet/aiskills.git
cd aiskills
python -m venv .venv && source .venv/bin/activate
pip install -e ".[dev,mcp]"
pre-commit install            # optional: run the checks before every commit

pytest                        # 204 tests
ruff check cli tests
ruff format --check cli tests
aiskills validate --strict
```

**Every pull request must pass** (enforced by CI):

| Check | Rule |
|---|---|
| Tests | Python 3.10, 3.11, 3.12 and 3.13 on Linux, plus Windows and macOS |
| Coverage | At or above 85% (`--cov-fail-under=85`) |
| Lint and format | `ruff check` and `ruff format --check` |
| Skills | `aiskills validate --strict` (schema plus cross-references) and `aiskills doctor` pass |
| Docs | Every relative link in the Markdown resolves; every example document passes `aiskills check` |
| Package | The built wheel is installed in a clean environment and smoke-tested from an empty project |
| Dependencies | `pip-audit` finds no known vulnerabilities |

Pull requests use the [PR checklist](.github/pull_request_template.md) and need review from [CODEOWNERS](.github/CODEOWNERS). See [CONTRIBUTING.md](CONTRIBUTING.md) for the full rules and [SECURITY.md](SECURITY.md) to report a vulnerability privately.

**How the package finds the library.** `skills/`, `templates/`, `workflows/` and `adapters/` live at the repository root so they are easy to read and edit. When the package is built, `setup.py` copies them into the wheel. The CLI looks for them in this order: `AISKILLS_DIR`, a source checkout, then the copy inside the installed package.

---

## Troubleshooting

| Problem | Fix |
|---|---|
| `pip install aiskills` installs nothing or the wrong package | AISkills is not on PyPI. Use `pipx install "git+https://github.com/karthikrshet/aiskills"` |
| `No skills found` | Reinstall: `pipx reinstall aiskills`, or `pip install --force-reinstall "git+https://github.com/karthikrshet/aiskills"` |
| My agent doesn't use the skills | Run `aiskills status` to check they are installed for the right agent, then restart the agent. Ask for a skill by name to test |
| `Kept N skill(s) you edited` | You changed those files. Keep your edits, or run `aiskills install <agent> --force` to replace them |
| `aiskills doctor` warns about `CONTEXT.md` | Replace the `[bracketed]` placeholder lines with your project's details |
| `MCP support is not installed` | `pipx install --force "aiskills[mcp] @ git+https://github.com/karthikrshet/aiskills"` |
| Use your own skill library | Point `AISKILLS_DIR` at a folder that contains `skills/` (and optionally `templates/` and `workflows/`) |

---

## Roadmap

- **0.2.0 (now):** `install`, `uninstall` and `status` for 6 agents, packaged library, workflows and 12 templates from the CLI, document creation and checking, worked examples, JSON output, hardened file handling, 204 tests.
- **0.3:** publish to PyPI, memory-design and tool-use evaluation skills, skill chaining.
- **0.4:** built-in RAGAS / DeepEval evaluation runners.
- **1.0:** stable release after community feedback.

See [CHANGELOG.md](CHANGELOG.md) for details.

---

## License

Apache License 2.0. See [LICENSE](LICENSE). Copyright (c) 2026 Karthik Rajesh Shet.
