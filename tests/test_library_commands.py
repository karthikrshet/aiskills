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
        assert runner.invoke(cli, ["new", "adr", "--out", "docs"]).exit_code == 0
        assert (tmp_path / "docs" / "ADR.md").exists()
        # unknown template
        assert runner.invoke(cli, ["new", "nope"]).exit_code == 1

    def test_new_refuses_paths_outside_project(self, runner, tmp_path, monkeypatch):
        project = tmp_path / "project"
        project.mkdir()
        monkeypatch.chdir(project)
        r = runner.invoke(cli, ["new", "adr", "--out", "../escape.md"])
        assert r.exit_code == 1
        assert not (tmp_path / "escape.md").exists()
