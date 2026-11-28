"""Filesystem path helpers for locating the AISkills library and project roots.

The *library root* is the directory that holds ``skills/``, ``templates/``,
``workflows/`` and ``adapters/``. It is found in this order:

1. ``AISKILLS_DIR`` environment variable (a library root that contains ``skills/``)
2. A source checkout of this repository (walking up from the installed package)
3. The copy bundled inside the installed wheel (``aiskills/_library``)
4. The current working directory (a project that vendors its own ``skills/``)
"""

from __future__ import annotations

import os
from pathlib import Path

_PACKAGE_DIR = Path(__file__).resolve().parent
_BUNDLED_LIBRARY = _PACKAGE_DIR / "_library"


def _has_skills(root: Path) -> bool:
    skills = root / "skills"
    return skills.is_dir() and any(skills.rglob("SKILL.md"))


def find_library_root(custom_dir: Path | str | None = None) -> Path:
    """Return the directory that contains skills/, templates/ and workflows/."""
    if custom_dir:
        return Path(custom_dir)

    env_dir = os.environ.get("AISKILLS_DIR")
    if env_dir:
        return Path(env_dir)

    # Source checkout / editable install: the package lives at <repo>/cli/aiskills.
    repo = _PACKAGE_DIR.parent.parent
    if _PACKAGE_DIR.parent.name == "cli" and _has_skills(repo):
        return repo

    # Installed wheel: the library is bundled next to the package code.
    if _has_skills(_BUNDLED_LIBRARY):
        return _BUNDLED_LIBRARY

    return Path.cwd()


def find_skills_root(custom_dir: Path | str | None = None) -> Path:
    """Locate the skills/ directory.

    ``custom_dir`` points directly at a skills directory (as ``--skills-dir`` does).
    """
    if custom_dir:
        return Path(custom_dir)
    return find_library_root() / "skills"


def find_templates_root() -> Path:
    """Locate the templates/ directory of the library."""
    return find_library_root() / "templates"


def find_workflows_root() -> Path:
    """Locate the workflows/ directory of the library."""
    return find_library_root() / "workflows"


def find_project_root(custom_dir: Path | str | None = None) -> Path:
    """Walk up from cwd to find a git root or pyproject.toml."""
    if custom_dir:
        return Path(custom_dir)

    cwd = Path.cwd()
    for parent in [cwd, *cwd.parents]:
        if (parent / ".git").exists() or (parent / "pyproject.toml").exists():
            return parent
    return cwd
