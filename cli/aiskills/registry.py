"""Skill discovery and registry for AISkills."""

from __future__ import annotations

import re
from pathlib import Path

import yaml

from aiskills.models import SkillMetadata
from aiskills.safety import MAX_SKILL_BYTES
from aiskills.search import search_skills

VALID_RISK = {"low", "medium", "high"}
VALID_STATUS = {"experimental", "alpha", "beta", "stable"}
VALID_CATEGORIES = {
    "discovery",
    "requirements",
    "architecture",
    "implementation",
    "testing",
    "debugging",
    "code-review",
    "security",
    "performance",
    "documentation",
    "ai/agent-design",
    "ai/rag",
    "ai/memory",
    "ai/prompting",
    "ai/context-engineering",
    "ai/evaluation",
    "ai/hallucination",
    "ai/guardrails",
    "ai/ai-security",
    "ai/production-ai",
}

NAME_PATTERN = re.compile(r"^[a-z][a-z0-9-]{1,48}[a-z0-9]$")


class SkillRegistry:
    """Discover and index all skills in the AISkills library."""

    def __init__(self, skills_root: Path) -> None:
        self.skills_root = skills_root
        self._skills: dict[str, SkillMetadata] = {}
        self._errors: list[str] = []
        self._loaded = False

    @property
    def errors(self) -> tuple[str, ...]:
        """Return skill files skipped during discovery and their reasons."""
        self._load()
        return tuple(self._errors)

    def _load(self) -> None:
        """Walk the skills directory and parse all SKILL.md files."""
        if self._loaded:
            return

        if not self.skills_root.exists():
            self._loaded = True
            return

        root = self.skills_root.resolve()
        for skill_md in sorted(self.skills_root.rglob("SKILL.md")):
            # Never follow a symlink that points outside the library.
            try:
                real = skill_md.resolve()
            except OSError:
                continue
            if root not in real.parents:
                self._errors.append(f"{skill_md}: skipped (symlink points outside {root})")
                continue
            if skill_md.stat().st_size > MAX_SKILL_BYTES:
                self._errors.append(f"{skill_md}: skipped (larger than {MAX_SKILL_BYTES} bytes)")
                continue
            try:
                metadata = _parse_skill_md(skill_md)
            except (OSError, UnicodeDecodeError, yaml.YAMLError) as exc:
                self._errors.append(f"{skill_md}: could not be read or parsed ({exc})")
                continue

            if metadata is None:
                self._errors.append(f"{skill_md}: missing or malformed YAML frontmatter")
                continue

            if not NAME_PATTERN.match(str(metadata.name)):
                self._errors.append(f"{skill_md}: invalid skill name {metadata.name!r}")
                continue

            if metadata.name in self._skills:
                self._errors.append(
                    f"{skill_md}: duplicate skill name '{metadata.name}' "
                    f"(already defined by {self._skills[metadata.name].path})"
                )
                continue

            self._skills[metadata.name] = metadata

        self._loaded = True

    def all(self) -> list[SkillMetadata]:
        """Return all discovered skills sorted by name."""
        self._load()
        return sorted(self._skills.values(), key=lambda s: s.name)

    def get(self, name: str) -> SkillMetadata | None:
        """Return a skill by name, or None if not found."""
        self._load()
        return self._skills.get(name)

    def search(self, query: str) -> list[SkillMetadata]:
        """Search skills by keyword with deterministic ranking."""
        return search_skills(self.all(), query)

    def names(self) -> set[str]:
        """Return the set of all skill names."""
        self._load()
        return set(self._skills.keys())


def _parse_skill_md(path: Path) -> SkillMetadata | None:
    """Parse a SKILL.md file and return a SkillMetadata object, or None on failure."""
    content = path.read_text(encoding="utf-8")

    if not content.startswith("---"):
        return None

    # Extract YAML frontmatter between the first two --- delimiters
    parts = content.split("---", 2)
    if len(parts) < 3:
        return None

    frontmatter_str = parts[1].strip()
    try:
        fm = yaml.safe_load(frontmatter_str)
    except yaml.YAMLError:
        return None

    if not isinstance(fm, dict):
        return None

    name = fm.get("name", "")
    description = fm.get("description", "")
    version = fm.get("version", "")
    category = fm.get("category", "")
    tags = fm.get("tags", [])
    risk = fm.get("risk", "")
    status = fm.get("status", "")
    related_skills = fm.get("related-skills", [])

    # Normalize description (strip YAML block scalar whitespace)
    if isinstance(description, str):
        description = description.strip()

    return SkillMetadata(
        name=str(name),
        description=str(description),
        version=str(version),
        category=str(category),
        tags=list(tags) if tags else [],
        risk=str(risk),
        status=str(status),
        related_skills=list(related_skills) if related_skills else [],
        path=path,
    )
