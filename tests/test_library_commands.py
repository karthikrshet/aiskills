"""Tests for workflows, templates, show and JSON output."""

from __future__ import annotations

import json
from pathlib import Path

import pytest
from aiskills.library import get_template, get_workflow, list_templates, list_workflows
from aiskills.main import cli
from aiskills.paths import find_library_root
from click.testing import CliRunner

REPO = Path(__file__).resolve().parents[1]


@pytest.fixture
def runner():
    return CliRunner()


def test_library_root_is_the_repo_checkout():
    assert find_library_root() == REPO


def test_library_root_env_override(tmp_path, monkeypatch):
    monkeypatch.setenv("AISKILLS_DIR", str(tmp_path))
    assert find_library_root() == tmp_path


def test_workflows_and_templates_are_listed():
    assert {w.name for w in list_workflows(REPO / "workflows")} >= {"bug-fixing", "rag-development"}
    assert {t.name for t in list_templates(REPO / "templates")} >= {"SPEC", "ADR", "DESIGN"}
    assert get_workflow(REPO / "workflows", "bug-fixing").title
    assert get_template(REPO / "templates", "spec").filename == "SPEC.md"
    assert get_template(REPO / "templates", "ADR.md").name == "ADR"
    assert get_template(REPO / "templates", "nope") is None


def test_missing_dirs_return_empty(tmp_path):
    assert list_workflows(tmp_path / "x") == []
    assert list_templates(tmp_path / "x") == []


class TestCommands:
    def test_show_prints_full_skill(self, runner):
        r = runner.invoke(cli, ["show", "tdd"])
        assert r.exit_code == 0
        assert r.output.startswith("---\nname: tdd")
        assert "## Purpose" in r.output

    def test_show_portable(self, runner):
        r = runner.invoke(cli, ["show", "tdd", "--portable"])
        assert "metadata:" in r.output

    def test_show_unknown_suggests(self, runner):
        r = runner.invoke(cli, ["show", "tddd"])
        assert r.exit_code == 1

    def test_list_json_and_filters(self, runner):
        data = json.loads(runner.invoke(cli, ["list", "--json"]).output)
        assert len(data) >= 20
        high = json.loads(runner.invoke(cli, ["list", "--json", "--risk", "high"]).output)
        assert high and all(s["risk"] == "high" for s in high)
        rag = json.loads(runner.invoke(cli, ["list", "--json", "--category", "ai/rag"]).output)
        assert [s["name"] for s in rag] == ["rag-architecture"]

    def test_search_and_info_json(self, runner):
        names = [
            s["name"] for s in json.loads(runner.invoke(cli, ["search", "rag", "--json"]).output)
        ]
        assert "rag-evaluation" in names
        info = json.loads(runner.invoke(cli, ["info", "tdd", "--json"]).output)
        assert info["name"] == "tdd"
        missing = runner.invoke(cli, ["info", "nope", "--json"])
        assert missing.exit_code == 1
        assert json.loads(missing.output)["found"] is False

    def test_workflow_list_and_show(self, runner):
        r = runner.invoke(cli, ["workflow"])
        assert "bug-fixing" in r.output
        r = runner.invoke(cli, ["workflow", "bug-fixing"])
        assert r.exit_code == 0 and "# Bug Fixing Workflow" in r.output
        assert runner.invoke(cli, ["workflow", "nope"]).exit_code == 1
        data = json.loads(runner.invoke(cli, ["workflow", "--json"]).output)
        assert len(data) == 6

    def test_templates_and_new(self, runner, tmp_path, monkeypatch):
        monkeypatch.chdir(tmp_path)
        assert "SPEC" in runner.invoke(cli, ["templates"]).output
        r = runner.invoke(cli, ["new", "spec"])
        assert r.exit_code == 0 and (tmp_path / "SPEC.md").exists()
        # no silent overwrite
        assert runner.invoke(cli, ["new", "spec"]).exit_code == 1
        assert runner.invoke(cli, ["new", "spec", "--force"]).exit_code == 0
        # into a folder
        (tmp_path / "docs").mkdir()
        assert runner.invoke(cli, ["new", "design", "--out", "docs"]).exit_code == 0
        assert (tmp_path / "docs" / "DESIGN.md").exists()
        # unknown template
        assert runner.invoke(cli, ["new", "nope"]).exit_code == 1

    def test_new_refuses_paths_outside_project(self, runner, tmp_path, monkeypatch):
        project = tmp_path / "project"
        project.mkdir()
        monkeypatch.chdir(project)
        r = runner.invoke(cli, ["new", "adr", "--out", "../escape.md"])
        assert r.exit_code == 1
        assert not (tmp_path / "escape.md").exists()


class TestDocuments:
    def test_new_fills_date_and_title(self, runner, tmp_path, monkeypatch):
        import datetime

        monkeypatch.chdir(tmp_path)
        r = runner.invoke(cli, ["new", "spec", "--title", "Doc search"])
        assert r.exit_code == 0, r.output
        text = (tmp_path / "SPEC.md").read_text()
        assert text.startswith("# Feature Specification: Doc search")
        assert datetime.date.today().isoformat() in text
        assert "[YYYY-MM-DD]" not in text

    def test_adrs_are_numbered(self, runner, tmp_path, monkeypatch):
        monkeypatch.chdir(tmp_path)
        runner.invoke(cli, ["new", "adr", "--title", "Use pgvector"])
        runner.invoke(cli, ["new", "adr", "--title", "Hybrid search!"])
        names = sorted(p.name for p in (tmp_path / "docs" / "adr").iterdir())
        assert names == ["0001-use-pgvector.md", "0002-hybrid-search.md"]
        assert (
            "# Architecture Decision Record: Use pgvector"
            in (tmp_path / "docs" / "adr" / "0001-use-pgvector.md").read_text()
        )

    def test_title_without_placeholder_is_appended(self):
        from aiskills.documents import fill_template

        assert fill_template("# Code Review Report\n", title="PR 12").startswith(
            "# Code Review Report: PR 12"
        )

    def test_check_finds_placeholders(self, runner, tmp_path, monkeypatch):
        monkeypatch.chdir(tmp_path)
        runner.invoke(cli, ["new", "postmortem"])
        r = runner.invoke(cli, ["check", "POSTMORTEM.md"])
        assert r.exit_code == 1
        assert "line" in r.output
        data = json.loads(runner.invoke(cli, ["check", "POSTMORTEM.md", "--json"]).output)
        assert data[0]["complete"] is False and data[0]["template_instructions_left"] is True

    def test_check_passes_finished_document(self, runner, tmp_path):
        doc = tmp_path / "done.md"
        doc.write_text(
            "# Done\n\n- [x] shipped\n- [ ] later\nSee [the docs](https://x.y)\n"
            "> [!NOTE]\n> fine\n\n```\nif a[i] > [b]: pass\n```\nRecall: NOT MEASURED\n"
        )
        r = runner.invoke(cli, ["check", str(doc)])
        assert r.exit_code == 0, r.output
        assert "NOT MEASURED" in r.output

    def test_every_template_creates_and_reports(self, runner, tmp_path, monkeypatch):
        from aiskills.paths import find_templates_root

        monkeypatch.chdir(tmp_path)
        for tpl in list_templates(find_templates_root()):
            if tpl.name == "CONTEXT":
                continue
            r = runner.invoke(cli, ["new", tpl.name, "--out", f"out/{tpl.name}.md"])
            assert r.exit_code == 0, (tpl.name, r.output)


class TestLibraryIntegrity:
    def test_shipped_library_is_consistent(self):
        from aiskills.validator import validate_library

        result = validate_library(REPO)
        assert result.errors == []
        assert result.warnings == []

    def test_broken_references_are_errors(self, tmp_path):
        from aiskills.validator import validate_library

        skill = tmp_path / "skills" / "testing" / "demo-skill"
        skill.mkdir(parents=True)
        (skill / "SKILL.md").write_text(
            "---\nname: demo-skill\ndescription: Demo.\nversion: '0.1.0'\ncategory: testing\n"
            "tags: [t]\nrisk: low\nstatus: alpha\nrelated-skills: [ghost-skill]\n---\n"
            "Use `templates/MISSING.md`.\n"
        )
        (tmp_path / "templates").mkdir()
        wf = tmp_path / "workflows" / "demo"
        wf.mkdir(parents=True)
        (wf / "README.md").write_text("# Demo\n\n### Stage 1: Plan (`no-such-skill`)\n")
        messages = " ".join(e.message for e in validate_library(tmp_path).errors)
        assert "ghost-skill" in messages
        assert "MISSING.md" in messages
        assert "no-such-skill" in messages

    def test_validate_strict_cli(self, runner):
        r = runner.invoke(cli, ["validate", "--strict"])
        assert r.exit_code == 0, r.output
