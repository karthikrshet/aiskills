"""Build hook: bundle the skill library inside the wheel.

The canonical skills/, templates/, workflows/ and adapters/ live at the repository
root so they are easy to read and edit on GitHub. When a wheel is built they are
copied into ``aiskills/_library`` so ``pip install aiskills`` works anywhere.
"""

from __future__ import annotations

import shutil
from pathlib import Path

from setuptools import setup
from setuptools.command.build_py import build_py

LIBRARY_DIRS = ("skills", "templates", "workflows", "adapters")


class BuildWithLibrary(build_py):
    def run(self) -> None:
        super().run()
        root = Path(__file__).resolve().parent
        target = Path(self.build_lib) / "aiskills" / "_library"
        for name in LIBRARY_DIRS:
            src = root / name
            if src.is_dir():
                dst = target / name
                if dst.exists():
                    shutil.rmtree(dst)
                shutil.copytree(src, dst, ignore=shutil.ignore_patterns("__pycache__", "*.pyc"))
        for name in ("AGENTS.md",):
            if (root / name).exists():
                shutil.copy2(root / name, target / name)


setup(cmdclass={"build_py": BuildWithLibrary})
