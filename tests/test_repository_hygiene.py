"""Guards for files that publishing workflows must never find modified."""

from __future__ import annotations

import shutil
import subprocess
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]


def _tracked_files() -> list[str]:
    if shutil.which("git") is None or not (ROOT / ".git").exists():
        pytest.skip("not a git checkout")
    result = subprocess.run(
        ["git", "ls-files"], cwd=ROOT, check=True, capture_output=True, text=True
    )
    return result.stdout.splitlines()


def test_install_generated_metadata_is_not_tracked():
    # Workflows run `pip install .`, which rewrites *.egg-info/PKG-INFO from
    # README.md. A tracked copy then shows as an unstaged change and the
    # publish step fails at `git pull --rebase`.
    tracked = _tracked_files()
    generated = [p for p in tracked if ".egg-info/" in p or p.startswith("build/")]
    assert generated == []


def test_install_generated_metadata_is_ignored():
    ignored = (ROOT / ".gitignore").read_text(encoding="utf-8").splitlines()
    assert "*.egg-info/" in ignored
    assert "build/" in ignored
