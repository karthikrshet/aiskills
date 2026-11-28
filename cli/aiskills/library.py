"""Workflows and document templates shipped with the AISkills library."""

from __future__ import annotations

import re
from dataclasses import dataclass
from pathlib import Path


@dataclass
class Workflow:
    name: str
    title: str
    summary: str
    path: Path

    def to_dict(self) -> dict[str, str]:
        return {
            "name": self.name,
            "title": self.title,
            "summary": self.summary,
            "path": str(self.path),
        }


@dataclass
class Template:
    name: str  # e.g. "SPEC"
    filename: str  # e.g. "SPEC.md"
    title: str
    path: Path

    def to_dict(self) -> dict[str, str]:
        return {
            "name": self.name,
            "filename": self.filename,
            "title": self.title,
            "path": str(self.path),
        }


def _title_and_summary(text: str) -> tuple[str, str]:
    title = ""
    summary = ""
    for line in text.splitlines():
        s = line.strip()
        if not title and s.startswith("# "):
            title = s[2:].strip()
            continue
        if title and s and not s.startswith(("#", ">", "|", "-", "```", "*", "<")):
            summary = re.sub(r"[*_`]", "", s)
            break
    return title, summary


def list_workflows(root: Path) -> list[Workflow]:
    if not root.is_dir():
        return []
    out = []
    for d in sorted(p for p in root.iterdir() if p.is_dir()):
        readme = d / "README.md"
        if readme.exists():
            title, summary = _title_and_summary(readme.read_text(encoding="utf-8"))
            out.append(Workflow(d.name, title or d.name, summary, readme))
    return out


def get_workflow(root: Path, name: str) -> Workflow | None:
    return next((w for w in list_workflows(root) if w.name == name), None)


def list_templates(root: Path) -> list[Template]:
    if not root.is_dir():
        return []
    out = []
    for f in sorted(root.glob("*.md")):
        title, _ = _title_and_summary(f.read_text(encoding="utf-8"))
        out.append(Template(f.stem, f.name, title or f.stem, f))
    return out


def get_template(root: Path, name: str) -> Template | None:
    key = name.upper().removesuffix(".MD")
    return next((t for t in list_templates(root) if t.name.upper() == key), None)
