# Claude Code Adapter

Claude Code loads skills in the open Agent Skills format: one folder per skill with a `SKILL.md` inside.
AISkills installs its 22 skills there in that format.

## Install

```bash
pipx install "git+https://github.com/karthikrshet/aiskills"      # or: pip install "git+https://github.com/karthikrshet/aiskills"

cd your-project
aiskills init --agent claude-code     # AGENTS.md + CONTEXT.md + skills in .claude/skills/
```

| Scope | Command | Folder |
|---|---|---|
| This project (commit it so your team gets it) | `aiskills install claude-code` | `.claude/skills/` |
| Every project on your machine | `aiskills install claude-code --global` | `~/.claude/skills/` |
| Only some skills | `aiskills install claude-code --skill tdd --skill grill-me` | |

Each skill lands as `.claude/skills/<skill-name>/SKILL.md`. Skills that link to a template
(ADR, SPEC, EVALUATION …) get a copy in `<skill-name>/templates/`, so the links keep working.

## Update and remove

```bash
aiskills status                 # what is installed, and whether updates are available
aiskills install claude-code        # update; skills you edited are kept (add --force to replace them)
aiskills uninstall claude-code      # removes only what AISkills installed
```

## Using the skills

Claude Code reads each skill's `name` and `description` and loads the full skill when your task matches.
You can also ask for one directly:

```text
Use the grill-me skill before we start on the OAuth feature.
Follow the bug-diagnosis skill for this failing test.
```

To give Claude Code the whole library on demand as well, add the MCP server:

```bash
claude mcp add aiskills -- aiskills mcp
```


## Check the setup

```bash
aiskills doctor
```
