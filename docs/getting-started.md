# Getting Started with AISkills

This guide helps you get AISkills running in your project in under 10 minutes.

---

## Prerequisites

- Python 3.10 or later
- pip
- An AI coding agent (Claude Code, Gemini CLI, Cursor, Codex, or any SKILL.md-compatible agent)

---

## Installation

### Install the CLI

AISkills is installed from GitHub (it is not on PyPI yet).

```bash
pipx install "git+https://github.com/karthikrshet/aiskills"
# or: pip install "git+https://github.com/karthikrshet/aiskills"
```

Verify installation:

```bash
aiskills --version
# aiskills, version 0.2.0
```

---

## Initialize AISkills in Your Project

```bash
cd your-project
aiskills init --agent claude-code   # or codex, cursor, gemini, copilot, agents, all
```

This creates:

```
your-project/
├── AGENTS.md                         ← Rules your AI coding agent reads first
├── CONTEXT.md                        ← Template to describe your project
└── .claude/skills/<skill>/SKILL.md   ← The 22 skills, where your agent looks for them
```

**Next step:** Open `CONTEXT.md` and replace the `[bracketed]` lines with your project details.
At minimum, fill in the project purpose, language and framework, architecture and key conventions.
Then run `aiskills doctor` to check the setup.

---

## Point Your Agent to AISkills

| Agent | Command | Folder |
|---|---|---|
| Claude Code | `aiskills install claude-code` | `.claude/skills/` |
| OpenAI Codex | `aiskills install codex` | `.agents/skills/` |
| Cursor | `aiskills install cursor` | `.cursor/skills/` |
| Gemini CLI | `aiskills install gemini` | `.gemini/skills/` |
| GitHub Copilot | `aiskills install copilot` | `.github/skills/` |
| Several agents at once | `aiskills install all` | all of the above that apply |

Add `--global` to install for your user account instead of one project, and `--dry-run` to preview.
Re-run the same command to update; skills you edited are kept unless you pass `--force`.

### Any other agent

Print a skill and paste it into the conversation:

```bash
aiskills show bug-diagnosis
aiskills workflow bug-fixing
```

See [adapters/](../adapters/) for agent-specific setup guides.

---

## Your First AISkills-Powered Task

### Example: Adding a feature with the right process

Instead of:
```
"Add a user authentication feature"
```

Tell your agent:
```
"Before starting, read AGENTS.md and CONTEXT.md in this repository.
Then use the requirements-analysis skill to analyze the authentication
feature requirement, then the architecture-design skill to design the
solution, then create an implementation plan."
```

Or if your agent auto-discovers skills:
```
"Add a user authentication feature"
```
*(The agent will automatically use the requirements-analysis and
implementation-planning skills based on the task context.)*

---

## Explore Available Skills

```bash
aiskills list
```

```
SKILL                     CATEGORY          RISK    STATUS
────────────────────────────────────────────────────────────
repository-discovery      discovery         low     alpha
requirements-analysis     requirements      low     alpha
requirement-clarification requirements      low     alpha
architecture-design       architecture      medium  alpha
implementation-planning   implementation    medium  alpha
tdd                       testing           low     alpha
bug-diagnosis             debugging         low     alpha
code-review               review            low     alpha
agent-design              ai/agent-design   medium  alpha
rag-architecture          ai/rag            medium  alpha
rag-evaluation            ai/evaluation     low     alpha
context-engineering       ai/context-eng.   low     alpha
ai-security-review        ai/ai-security    low     alpha
production-readiness      ai/production-ai  high    alpha
```

---

## Search for Relevant Skills

```bash
aiskills search "RAG"
# → rag-architecture, rag-evaluation, context-engineering

aiskills search "security"
# → ai-security-review, code-review

aiskills search "testing"
# → tdd, code-review
```

---

## Get Skill Details

```bash
aiskills info rag-evaluation
```

---

## Run Validation

Check that all skills in your local copy are valid:

```bash
aiskills validate
```

---

## Check Repository Health

```bash
aiskills doctor
```

This checks:
- `AGENTS.md` present
- `CONTEXT.md` present and filled in
- No placeholder content in CONTEXT.md
- Skills directory accessible

---

## Next Steps

- Read [Concepts](concepts.md) to understand the AISkills model
- Explore [AI Engineering](ai-engineering.md) for RAG, agent, and evaluation skills
- See [Workflows](../workflows/) for end-to-end engineering pipelines
- Read [Skill Authoring](skill-authoring.md) to create your own skills

---

## Quick Reference

```bash
aiskills init                    # Initialize in current project
aiskills list                    # List all skills
aiskills search <query>          # Search by keyword
aiskills info <skill-name>       # Skill details
aiskills validate                # Validate all skills
aiskills doctor                  # Repository health check
```

---

*AISkills v0.1.0 — alpha. See [CHANGELOG.md](../CHANGELOG.md) for what's new.*
