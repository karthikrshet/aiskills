# OpenAI Codex Adapter

OpenAI Codex loads skills in the open Agent Skills format: one folder per skill with a `SKILL.md` inside.
AISkills installs its 22 skills there in that format.

## Install

```bash
pipx install "git+https://github.com/karthikrshet/aiskills"      # or: pip install "git+https://github.com/karthikrshet/aiskills"

cd your-project
aiskills init --agent codex     # AGENTS.md + CONTEXT.md + skills in .agents/skills/
```

| Scope | Command | Folder |
|---|---|---|
| This project (commit it so your team gets it) | `aiskills install codex` | `.agents/skills/` |
| Every project on your machine | `aiskills install codex --global` | `~/.codex/skills/` |
| Only some skills | `aiskills install codex --skill tdd --skill grill-me` | |

Each skill lands as `.agents/skills/<skill-name>/SKILL.md`. Skills that link to a template
(ADR, SPEC, EVALUATION …) get a copy in `<skill-name>/templates/`, so the links keep working.

## Update and remove

```bash
aiskills status                 # what is installed, and whether updates are available
aiskills install codex        # update; skills you edited are kept (add --force to replace them)
aiskills uninstall codex      # removes only what AISkills installed
```

## Using the skills

Codex reads `AGENTS.md` at the start of every task and discovers skills in `.agents/skills/`.
Mention a skill by name to make sure it is used:

```text
Use the implementation-planning skill, then the tdd skill, to add rate limiting.
```

`aiskills install agents` writes to the same `.agents/skills/` folder, which Cursor, Gemini CLI,
Amp and OpenCode also read.


## Check the setup

```bash
aiskills doctor
```
