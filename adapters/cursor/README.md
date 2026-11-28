# Cursor Adapter

Cursor loads skills in the open Agent Skills format: one folder per skill with a `SKILL.md` inside.
AISkills installs its 22 skills there in that format.

## Install

```bash
pipx install "git+https://github.com/karthikrshet/aiskills"      # or: pip install "git+https://github.com/karthikrshet/aiskills"

cd your-project
aiskills init --agent cursor     # AGENTS.md + CONTEXT.md + skills in .cursor/skills/
```

| Scope | Command | Folder |
|---|---|---|
| This project (commit it so your team gets it) | `aiskills install cursor` | `.cursor/skills/` |
| Every project on your machine | `aiskills install cursor --global` | `~/.cursor/skills/` |
| Only some skills | `aiskills install cursor --skill tdd --skill grill-me` | |

Each skill lands as `.cursor/skills/<skill-name>/SKILL.md`. Skills that link to a template
(ADR, SPEC, EVALUATION …) get a copy in `<skill-name>/templates/`, so the links keep working.

## Update and remove

```bash
aiskills status                 # what is installed, and whether updates are available
aiskills install cursor        # update; skills you edited are kept (add --force to replace them)
aiskills uninstall cursor      # removes only what AISkills installed
```

## Using the skills

Cursor's agent picks a skill when your request matches its description. Type `/` in Agent chat
and search a skill's name to run it by hand.

Cursor also reads `.agents/skills/` and `.claude/skills/`, so if your team already runs
`aiskills install agents` or `aiskills install claude-code` you do not need a third copy.


## Check the setup

```bash
aiskills doctor
```
