"""Create documents from templates and check that filled-in documents are complete."""

from __future__ import annotations

import datetime as _dt
import re
from dataclasses import dataclass, field
from pathlib import Path

# "[Feature Name]", "[YYYY-MM-DD]" … but not markdown links "[text](url)",
# task-list boxes "[ ]" / "[x]", or GitHub callouts "[!NOTE]".
PLACEHOLDER = re.compile(r"\[(?![ xX]\])(?!!)([^\[\]\n]{2,120})\](?!\()")
TEMPLATE_COMMENT = re.compile(r"<!--\s*\n?\s*Template:", re.IGNORECASE)
NOT_MEASURED = re.compile(r"\bNOT MEASURED\b")


def slugify(text: str, max_len: int = 60) -> str:
    slug = re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")
    return slug[:max_len].rstrip("-") or "untitled"


def fill_template(text: str, title: str | None = None, today: _dt.date | None = None) -> str:
    """Fill the obvious placeholders: today's date and, if given, the title."""
    today = today or _dt.date.today()
    text = text.replace("[YYYY-MM-DD HH:MM]", _dt.datetime.now().strftime("%Y-%m-%d %H:%M"))
    text = text.replace("[YYYY-MM-DD]", today.isoformat())
    if title:
        lines = text.split("\n")
        for i, line in enumerate(lines):
            if line.startswith("# "):
                # "# Feature Specification: [Feature Name]" → "# Feature Specification: <title>"
                # "# Code Review Report"                   → "# Code Review Report: <title>"
                m = PLACEHOLDER.search(line)
                lines[i] = line[: m.start()] + title + line[m.end() :] if m else f"{line}: {title}"
                break
        text = "\n".join(lines)
    return text


def next_adr_number(folder: Path) -> int:
    """ADRs are numbered 0001, 0002 … in their folder."""
    numbers = [int(m.group(1)) for p in folder.glob("*.md") if (m := re.match(r"(\d{4})-", p.name))]
    return max(numbers, default=0) + 1


@dataclass
class DocumentReport:
    path: Path
    placeholders: list[tuple[int, str]] = field(default_factory=list)
    template_comment: bool = False
    not_measured: int = 0

    @property
    def complete(self) -> bool:
        return not self.placeholders and not self.template_comment


def check_document(path: Path) -> DocumentReport:
    """Find unfilled placeholders in a document created from a template."""
    text = path.read_text(encoding="utf-8")
    report = DocumentReport(path=path)
    report.template_comment = bool(TEMPLATE_COMMENT.search(text))
    report.not_measured = len(NOT_MEASURED.findall(text))
    in_code = False
    for lineno, line in enumerate(text.splitlines(), start=1):
        if line.strip().startswith("```"):
            in_code = not in_code
            continue
        if in_code:
            continue
        for m in PLACEHOLDER.finditer(line):
            report.placeholders.append((lineno, m.group(0)))
    return report
