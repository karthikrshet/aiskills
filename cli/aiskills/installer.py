"""Install AISkills into the folders that coding agents read skills from.

Every supported agent reads the open Agent Skills layout: one folder per skill,
each containing a ``SKILL.md``. Agents differ only in *where* that folder lives.

Safety model
------------
* A manifest (``.aiskills-manifest.json``) records every skill this tool wrote and
  a hash of the file it wrote.
* Re-installing only overwrites a skill if it is unchanged since we installed it.
  A skill the user edited is left alone unless ``force=True``.
* Uninstall only removes skills listed in the manifest, never anything else.
"""

from __future__ import annotations

import hashlib
import json
import re
from dataclasses import dataclass, field
from pathlib import Path

import yaml

from aiskills import __version__
from aiskills.models import SkillMetadata
from aiskills.registry import SkillRegistry
from aiskills.safety import SKILL_NAME, atomic_write, check_skill_name, reject_symlink

MANIFEST_NAME = ".aiskills-manifest.json"

# Project-level and user-level (global) skill folders for each agent.
AGENT_TARGETS: dict[str, dict[str, str]] = {
    "claude-code": {
        "project": ".claude/skills",
        "global": "~/.claude/skills",
        "label": "Claude Code",
    },
    "codex": {"project": ".agents/skills", "global": "~/.codex/skills", "label": "OpenAI Codex"},
    "cursor": {"project": ".cursor/skills", "global": "~/.cursor/skills", "label": "Cursor"},
    "gemini": {"project": ".gemini/skills", "global": "~/.gemini/skills", "label": "Gemini CLI"},
    "copilot": {
        "project": ".github/skills",
        "global": "~/.copilot/skills",
        "label": "GitHub Copilot",
    },
    "agents": {
        "project": ".agents/skills",
        "global": "~/.agents/skills",
        "label": "Shared .agents/skills (Codex, Cursor, Gemini CLI, Amp, OpenCode …)",
    },
}

ALL_AGENTS = ("claude-code", "agents", "gemini")

TEMPLATE_REF = re.compile(r"(?<![\w/.-])templates/([A-Z][A-Z_]*\.md)")


@dataclass
class InstallAction:
    skill: str
    path: Path
    action: str  # "install", "update", "unchanged", "skip-modified", "remove"


@dataclass
class InstallResult:
    agent: str
    target: Path
    actions: list[InstallAction] = field(default_factory=list)
    dry_run: bool = False

    def count(self, action: str) -> int:
        return sum(1 for a in self.actions if a.action == action)


def resolve_target(agent: str, scope: str = "project", project_root: Path | None = None) -> Path:
    """Return the skills folder for ``agent`` in the given scope."""
    if agent not in AGENT_TARGETS:
        raise ValueError(f"Unknown agent '{agent}'. Choose from: {', '.join(AGENT_TARGETS)}")
    if scope == "global":
        return Path(AGENT_TARGETS[agent]["global"]).expanduser()
    return (project_root or Path.cwd()) / AGENT_TARGETS[agent]["project"]


def _sha(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def _split_frontmatter(content: str) -> tuple[dict, str]:
    if not content.startswith("---"):
        return {}, content
    parts = content.split("---", 2)
    if len(parts) < 3:
        return {}, content
    return yaml.safe_load(parts[1]) or {}, parts[2].lstrip("\n")


def render_skill(skill: SkillMetadata) -> str:
    """Rewrite a library SKILL.md into the portable Agent Skills format.

    Agents only require ``name`` and a one-line ``description``. AISkills-specific
    fields move under ``metadata`` so strict loaders accept the file, and template
    links point at the copies shipped inside the skill folder.
    """
    raw = skill.path.read_text(encoding="utf-8")
    meta, body = _split_frontmatter(raw)
    description = " ".join(str(meta.get("description", skill.description)).split())
    if len(description) > 1024:
        description = description[:1021].rstrip() + "..."

    frontmatter = {
        "name": skill.name,
        "description": description,
        "metadata": {
            "source": "aiskills",
            "aiskills-version": __version__,
            "skill-version": str(meta.get("version", skill.version)),
            "category": skill.category,
            "risk": skill.risk,
            "status": skill.status,
            "tags": list(skill.tags),
            "related-skills": list(skill.related_skills),
        },
    }
    header = yaml.safe_dump(frontmatter, sort_keys=False, allow_unicode=True, width=1000)
    return f"---\n{header}---\n\n{body}"


def referenced_templates(content: str) -> list[str]:
    return sorted(set(TEMPLATE_REF.findall(content)))


def _load_manifest(target: Path) -> dict:
    path = target / MANIFEST_NAME
    if not path.exists():
        return {}
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (json.JSONDecodeError, OSError, UnicodeDecodeError):
        return {}
    if not isinstance(data, dict) or not isinstance(data.get("skills", {}), dict):
        return {}
    # Drop entries whose names are not plain slugs; they could not have come from us.
    data["skills"] = {
        k: v
        for k, v in data.get("skills", {}).items()
        if isinstance(v, dict) and SKILL_NAME.match(k)
    }
    return data


def _save_manifest(target: Path, manifest: dict) -> None:
    atomic_write(target / MANIFEST_NAME, json.dumps(manifest, indent=2) + "\n")


def install_skills(
    registry: SkillRegistry,
    target: Path,
    agent: str,
    templates_root: Path | None = None,
    names: list[str] | None = None,
    force: bool = False,
    dry_run: bool = False,
) -> InstallResult:
    """Copy skills into ``target`` as ``<target>/<skill>/SKILL.md``."""
    skills = registry.all()
    if names:
        wanted = set(names)
        unknown = wanted - set(registry.names())
        if unknown:
            raise ValueError(f"Unknown skill(s): {', '.join(sorted(unknown))}")
        skills = [s for s in skills if s.name in wanted]

    reject_symlink(target)
    manifest = _load_manifest(target)
    installed: dict[str, dict] = manifest.get("skills", {})
    result = InstallResult(agent=agent, target=target, dry_run=dry_run)

    for skill in skills:
        check_skill_name(skill.name)
        content = render_skill(skill)
        skill_dir = target / skill.name
        skill_file = skill_dir / "SKILL.md"
        action = "install"

        if skill_file.exists():
            current = skill_file.read_text(encoding="utf-8")
            recorded = installed.get(skill.name, {}).get("sha256")
            if current == content:
                action = "unchanged"
            elif recorded and _sha(current) == recorded:
                action = "update"
            elif force:
                action = "update"
            else:
                action = "skip-modified"

        result.actions.append(InstallAction(skill.name, skill_dir, action))
        if dry_run or action in ("unchanged", "skip-modified"):
            continue

        reject_symlink(skill_file)
        atomic_write(skill_file, content)
        files = ["SKILL.md"]

        # Ship the templates the skill links to, so relative links keep working.
        if templates_root and templates_root.is_dir():
            for tpl in referenced_templates(content):
                src = templates_root / tpl
                if src.is_file() and not src.is_symlink():
                    atomic_write(skill_dir / "templates" / tpl, src.read_text(encoding="utf-8"))
                    files.append(f"templates/{tpl}")

        installed[skill.name] = {
            "version": skill.version,
            "sha256": _sha(content),
            "files": files,
        }

    if not dry_run:
        manifest.update({"tool": "aiskills", "aiskills-version": __version__, "agent": agent})
        manifest["skills"] = installed
        _save_manifest(target, manifest)
    return result


def uninstall_skills(
    target: Path, names: list[str] | None = None, dry_run: bool = False
) -> list[str]:
    """Remove skills that AISkills installed. Returns the names removed."""
    manifest = _load_manifest(target)
    installed: dict[str, dict] = manifest.get("skills", {})
    to_remove = [n for n in installed if not names or n in names]
    if dry_run:
        return to_remove

    reject_symlink(target)
    for name in to_remove:
        check_skill_name(name)
        skill_dir = target / name
        # Only delete the files we wrote, then the folder if it is empty.
        for rel in installed[name].get("files", ["SKILL.md"]):
            f = skill_dir / rel
            # The manifest is a file on disk: never trust it to point outside the skill folder.
            if ".." in Path(rel).parts or Path(rel).is_absolute():
                continue
            if f.is_file() and not f.is_symlink():
                f.unlink()
        for sub in (skill_dir / "templates", skill_dir):
            if sub.is_dir() and not any(sub.iterdir()):
                sub.rmdir()
        installed.pop(name, None)

    if installed:
        manifest["skills"] = installed
        _save_manifest(target, manifest)
    elif (target / MANIFEST_NAME).exists():
        (target / MANIFEST_NAME).unlink()
    return to_remove


def installed_status(target: Path, registry: SkillRegistry | None = None) -> dict:
    """Describe what is installed in ``target`` and whether it is out of date."""
    manifest = _load_manifest(target)
    skills: dict[str, dict] = manifest.get("skills", {})
    outdated: list[str] = []
    modified: list[str] = []
    for name, info in skills.items():
        f = target / name / "SKILL.md"
        if f.exists() and _sha(f.read_text(encoding="utf-8")) != info.get("sha256"):
            modified.append(name)
        if registry:
            skill = registry.get(name)
            if skill and render_skill(skill) != (
                f.read_text(encoding="utf-8") if f.exists() else ""
            ):
                if name not in modified:
                    outdated.append(name)
    return {
        "target": str(target),
        "installed": sorted(skills),
        "aiskills_version": manifest.get("aiskills-version"),
        "outdated": sorted(outdated),
        "modified": sorted(modified),
    }
