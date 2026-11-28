"""Keep the documentation honest: examples are complete and every relative link works."""

from __future__ import annotations

import re
from pathlib import Path

import pytest
from aiskills.documents import check_document

REPO = Path(__file__).resolve().parents[1]
LINK = re.compile(r"\]\(([^)#\s]+)(?:#[^)]*)?\)")
DOC_DIRS = ["", "docs", "adapters", "examples", "workflows", "templates", ".github"]


def _markdown_files() -> list[Path]:
    files: list[Path] = []
    for d in DOC_DIRS:
        base = REPO / d
        pattern = "*.md" if d == "" else "**/*.md"
        files.extend(p for p in base.glob(pattern) if ".venv" not in p.parts)
    return sorted(set(files))


def _example_documents() -> list[Path]:
    return sorted((REPO / "examples").rglob("*.md"))


@pytest.mark.parametrize("doc", _example_documents(), ids=lambda p: str(p.relative_to(REPO)))
def test_examples_have_no_unfilled_placeholders(doc: Path):
    report = check_document(doc)
    assert report.complete, f"{doc}: unfilled {report.placeholders[:5]}"


@pytest.mark.parametrize("doc", _markdown_files(), ids=lambda p: str(p.relative_to(REPO)))
def test_relative_links_resolve(doc: Path):
    broken = []
    in_code = False
    for line in doc.read_text(encoding="utf-8").splitlines():
        if line.strip().startswith("```"):
            in_code = not in_code
        if in_code:
            continue
        for target in LINK.findall(line):
            if target.startswith(("http://", "https://", "mailto:")) or target.startswith("<"):
                continue
            if not (doc.parent / target).exists():
                broken.append(target)
    assert not broken, f"{doc.relative_to(REPO)} has broken links: {broken}"


def test_readme_numbers_match_the_library():
    from aiskills.library import list_templates, list_workflows
    from aiskills.registry import SkillRegistry

    readme = (REPO / "README.md").read_text(encoding="utf-8")
    skills = len(SkillRegistry(REPO / "skills").all())
    workflows = len(list_workflows(REPO / "workflows"))
    templates = len([t for t in list_templates(REPO / "templates") if t.name != "CONTEXT"])
    assert f"{skills} skills" in readme
    assert f"{workflows} workflows" in readme
    assert f"{templates} document templates" in readme
