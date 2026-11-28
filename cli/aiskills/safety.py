"""Small, strict helpers that keep file operations inside safe boundaries."""

from __future__ import annotations

import os
import re
import tempfile
from pathlib import Path

SKILL_NAME = re.compile(r"^[a-z][a-z0-9-]{1,48}[a-z0-9]$")
MAX_SKILL_BYTES = 512 * 1024  # a SKILL.md larger than this is almost certainly not a skill


class UnsafePathError(ValueError):
    """Raised when a path would escape its allowed root or follow a symlink out."""


def check_skill_name(name: str) -> str:
    """Skill names become folder names, so they must be plain slugs."""
    if not SKILL_NAME.match(name or ""):
        raise UnsafePathError(
            f"Invalid skill name {name!r}: use lowercase letters, digits and hyphens (3-50 chars)."
        )
    return name


def ensure_within(path: Path, root: Path) -> Path:
    """Return ``path`` resolved, or raise if it is outside ``root``."""
    resolved_root = root.resolve()
    resolved = path.resolve()
    if resolved != resolved_root and resolved_root not in resolved.parents:
        raise UnsafePathError(f"Refusing to write outside {resolved_root}: {resolved}")
    return resolved


def reject_symlink(path: Path) -> None:
    """Refuse to write through a symlink (it could point anywhere)."""
    for p in (path, *path.parents):
        if p.is_symlink():
            raise UnsafePathError(f"Refusing to write through a symlink: {p}")
        if p == p.parent:
            break


def atomic_write(path: Path, text: str) -> None:
    """Write text so a crash never leaves a half-written file behind."""
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, tmp = tempfile.mkstemp(dir=path.parent, prefix=f".{path.name}.", suffix=".tmp")
    try:
        with os.fdopen(fd, "w", encoding="utf-8", newline="\n") as fh:
            fh.write(text)
        os.replace(tmp, path)
    except BaseException:
        if os.path.exists(tmp):
            os.unlink(tmp)
        raise
