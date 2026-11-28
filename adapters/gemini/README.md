# Gemini CLI Adapter

Gemini CLI loads skills in the open Agent Skills format: one folder per skill with a `SKILL.md` inside.
AISkills installs its 22 skills there in that format.

## Install

```bash
pipx install "git+https://github.com/karthikrshet/aiskills"      # or: pip install "git+https://github.com/karthikrshet/aiskills"

cd your-project
aiskills init --agent gemini     # AGENTS.md + CONTEXT.md + skills in .gemini/skills/
```

| Scope | Command | Folder |
|---|---|---|
| This project (commit it so your team gets it) | `aiskills install gemini` | `.gemini/skills/` |
| Every project on your machine | `aiskills install gemini --global` | `~/.gemini/skills/` |
| Only some skills | `aiskills install gemini --skill tdd --skill grill-me` | |

Each skill lands as `.gemini/skills/<skill-name>/SKILL.md`. Skills that link to a template
(ADR, SPEC, EVALUATION …) get a copy in `<skill-name>/templates/`, so the links keep working.

## Update and remove

```bash
aiskills status                 # what is installed, and whether updates are available
aiskills install gemini        # update; skills you edited are kept (add --force to replace them)
aiskills uninstall gemini      # removes only what AISkills installed
```

## Using the skills

Gemini CLI loads skill names and descriptions at startup and the full skill only when needed,
so all 22 skills cost very little context. Ask for one by name if you want it explicitly:

```text
Use the rag-architecture skill to design search over our docs.
```

`aiskills install all` installs for Claude Code, the shared `.agents/skills/` folder and Gemini CLI at once.


## Check the setup

```bash
aiskills doctor
```
