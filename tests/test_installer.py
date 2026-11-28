"""Tests for installing skills into agent folders."""

from __future__ import annotations

import json
import sys
from pathlib import Path

import pytest
import yaml
from aiskills.installer import (
    MANIFEST_NAME,
    install_skills,
    installed_status,
    referenced_templates,
    render_skill,
    resolve_target,
    uninstall_skills,
)
from aiskills.main import cli
from aiskills.registry import SkillRegistry
from aiskills.safety import UnsafePathError, check_skill_name, ensure_within
from click.testing import CliRunner

REPO = Path(__file__).resolve().parents[1]


@pytest.fixture
def registry() -> SkillRegistry:
    return SkillRegistry(REPO / "skills")


@pytest.fixture
def target(tmp_path: Path) -> Path:
    return tmp_path / ".claude" / "skills"


def _frontmatter(path: Path) -> dict:
    return yaml.safe_load(path.read_text(encoding="utf-8").split("---", 2)[1])


class TestRender:
    def test_portable_frontmatter_has_only_standard_keys(self, registry):
        text = render_skill(registry.get("tdd"))
        fm = yaml.safe_load(text.split("---", 2)[1])
        assert set(fm) == {"name", "description", "metadata"}
        assert fm["name"] == "tdd"
        assert "\n" not in fm["description"]
        assert len(fm["description"]) <= 1024
        assert fm["metadata"]["source"] == "aiskills"

    def test_body_is_preserved(self, registry):
        skill = registry.get("tdd")
        assert "## Purpose" in render_skill(skill)

    def test_every_library_skill_renders(self, registry):
        for skill in registry.all():
            fm = yaml.safe_load(render_skill(skill).split("---", 2)[1])
            assert fm["name"] == skill.name

    def test_template_references_are_found(self):
        assert referenced_templates("see templates/ADR.md and templates/SPEC.md") == [
            "ADR.md",
            "SPEC.md",
        ]
        assert referenced_templates("my_templates/ADR.md") == []


class TestInstall:
    def test_installs_flat_skill_folders(self, registry, target):
        result = install_skills(registry, target, "claude-code", REPO / "templates")
        assert result.count("install") == len(registry.all())
        for skill in registry.all():
            assert (target / skill.name / "SKILL.md").is_file()
        assert (target / MANIFEST_NAME).is_file()

    def test_copies_referenced_templates(self, registry, target):
        install_skills(
            registry, target, "claude-code", REPO / "templates", names=["rag-evaluation"]
        )
        assert (target / "rag-evaluation" / "templates" / "EVALUATION.md").is_file()

    def test_subset_and_unknown_skill(self, registry, target):
        install_skills(registry, target, "claude-code", names=["tdd"])
        assert [p.name for p in target.iterdir() if p.is_dir()] == ["tdd"]
        with pytest.raises(ValueError, match="Unknown skill"):
            install_skills(registry, target, "claude-code", names=["nope"])

    def test_reinstall_is_idempotent(self, registry, target):
        install_skills(registry, target, "claude-code", names=["tdd"])
        again = install_skills(registry, target, "claude-code", names=["tdd"])
        assert again.count("unchanged") == 1

    def test_user_edits_are_kept_without_force(self, registry, target):
        install_skills(registry, target, "claude-code", names=["tdd"])
        f = target / "tdd" / "SKILL.md"
        f.write_text(f.read_text() + "\nmy notes\n")
        result = install_skills(registry, target, "claude-code", names=["tdd"])
        assert result.count("skip-modified") == 1
        assert "my notes" in f.read_text()
        install_skills(registry, target, "claude-code", names=["tdd"], force=True)
        assert "my notes" not in f.read_text()

    def test_unmanaged_existing_skill_is_not_overwritten(self, registry, target):
        (target / "tdd").mkdir(parents=True)
        (target / "tdd" / "SKILL.md").write_text("---\nname: tdd\ndescription: mine\n---\nmine\n")
        result = install_skills(registry, target, "claude-code", names=["tdd"])
        assert result.count("skip-modified") == 1
        assert "mine" in (target / "tdd" / "SKILL.md").read_text()

    def test_dry_run_writes_nothing(self, registry, target):
        result = install_skills(registry, target, "claude-code", dry_run=True)
        assert result.count("install") == len(registry.all())
        assert not target.exists()

    @pytest.mark.skipif(sys.platform == "win32", reason="symlinks need admin rights on Windows")
    def test_refuses_symlinked_target(self, registry, tmp_path):
        real = tmp_path / "elsewhere"
        real.mkdir()
        link = tmp_path / "link"
        link.symlink_to(real, target_is_directory=True)
        with pytest.raises(UnsafePathError):
            install_skills(registry, link / "skills", "claude-code")


class TestUninstallAndStatus:
    def test_uninstall_removes_only_managed_skills(self, registry, target):
        install_skills(registry, target, "claude-code", names=["tdd", "grill-me"])
        (target / "my-own-skill").mkdir()
        (target / "my-own-skill" / "SKILL.md").write_text("mine")
        removed = uninstall_skills(target)
        assert sorted(removed) == ["grill-me", "tdd"]
        assert (target / "my-own-skill" / "SKILL.md").exists()
        assert not (target / "tdd").exists()
        assert not (target / MANIFEST_NAME).exists()

    def test_uninstall_ignores_tampered_manifest(self, registry, target, tmp_path):
        install_skills(registry, target, "claude-code", names=["tdd"])
        victim = tmp_path / "victim.txt"
        victim.write_text("keep me")
        manifest = json.loads((target / MANIFEST_NAME).read_text())
        manifest["skills"]["tdd"]["files"] = ["../../../victim.txt", "SKILL.md"]
        manifest["skills"]["../evil"] = {"files": ["x"]}
        (target / MANIFEST_NAME).write_text(json.dumps(manifest))
        uninstall_skills(target)
        assert victim.read_text() == "keep me"

    def test_status_reports_modified(self, registry, target):
        install_skills(registry, target, "claude-code", names=["tdd"])
        assert installed_status(target, registry)["installed"] == ["tdd"]
        f = target / "tdd" / "SKILL.md"
        f.write_text(f.read_text() + "x")
        assert installed_status(target, registry)["modified"] == ["tdd"]

    def test_corrupt_manifest_is_treated_as_empty(self, target):
        target.mkdir(parents=True)
        (target / MANIFEST_NAME).write_text("{not json")
        assert installed_status(target)["installed"] == []


class TestTargets:
    def test_project_and_global_targets(self, tmp_path):
        assert resolve_target("claude-code", "project", tmp_path) == tmp_path / ".claude/skills"
        assert resolve_target("agents", "project", tmp_path) == tmp_path / ".agents/skills"
        assert resolve_target("claude-code", "global").parts[-2:] == (".claude", "skills")
        with pytest.raises(ValueError):
            resolve_target("nope")


class TestSafety:
    @pytest.mark.parametrize("bad", ["../x", "a/b", "UPPER", "x", "", "a" * 60, "-lead"])
    def test_bad_skill_names(self, bad):
        with pytest.raises(UnsafePathError):
            check_skill_name(bad)

    def test_ensure_within(self, tmp_path):
        assert ensure_within(tmp_path / "a" / "b.md", tmp_path)
        with pytest.raises(UnsafePathError):
            ensure_within(tmp_path / ".." / "x.md", tmp_path)


class TestCLIInstallCommands:
    @pytest.fixture
    def runner(self):
        return CliRunner()

    def test_install_status_uninstall(self, runner, tmp_path, monkeypatch):
        monkeypatch.chdir(tmp_path)
        r = runner.invoke(cli, ["install", "claude-code", "--skill", "tdd"])
        assert r.exit_code == 0, r.output
        assert (tmp_path / ".claude/skills/tdd/SKILL.md").exists()
        r = runner.invoke(cli, ["status", "--json"])
        data = json.loads(r.output)
        assert data[0]["installed"] == ["tdd"]
        r = runner.invoke(cli, ["uninstall", "claude-code", "-y"])
        assert r.exit_code == 0
        assert not (tmp_path / ".claude/skills/tdd").exists()

    def test_install_all(self, runner, tmp_path, monkeypatch):
        monkeypatch.chdir(tmp_path)
        r = runner.invoke(cli, ["install", "all", "--skill", "grill-me"])
        assert r.exit_code == 0, r.output
        for folder in (".claude/skills", ".agents/skills", ".gemini/skills"):
            assert (tmp_path / folder / "grill-me" / "SKILL.md").exists()

    def test_install_unknown_skill_fails(self, runner, tmp_path, monkeypatch):
        monkeypatch.chdir(tmp_path)
        r = runner.invoke(cli, ["install", "cursor", "--skill", "nope"])
        assert r.exit_code == 1
        assert "Unknown skill" in r.output

    def test_uninstall_asks_for_confirmation(self, runner, tmp_path, monkeypatch):
        monkeypatch.chdir(tmp_path)
        runner.invoke(cli, ["install", "cursor", "--skill", "tdd"])
        r = runner.invoke(cli, ["uninstall", "cursor"], input="n\n")
        assert r.exit_code == 1
        assert (tmp_path / ".cursor/skills/tdd/SKILL.md").exists()

    def test_init_with_agent(self, runner, tmp_path, monkeypatch):
        monkeypatch.chdir(tmp_path)
        r = runner.invoke(cli, ["init", "--agent", "claude-code"])
        assert r.exit_code == 0, r.output
        assert (tmp_path / "AGENTS.md").exists()
        assert (tmp_path / ".claude/skills/repository-discovery/SKILL.md").exists()
        assert "[Your project name]" in (tmp_path / "CONTEXT.md").read_text()
