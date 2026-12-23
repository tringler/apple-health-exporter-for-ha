# File: test_set_project_version.py
# Description: Tests that release versions are written to manifest.json and pyproject.toml.

"""Project version writer tests."""

from __future__ import annotations

import json
from pathlib import Path

from set_project_version import set_project_version


def test_set_project_version_updates_manifest_and_pyproject(tmp_path: Path) -> None:
    """Both version files receive the same release version."""
    manifest = tmp_path / "manifest.json"
    pyproject = tmp_path / "pyproject.toml"
    manifest.write_text('{\n  "version": "1.0.0"\n}\n', encoding="utf-8")
    pyproject.write_text('[project]\nversion = "1.0.0"\n', encoding="utf-8")

    set_project_version("1.0.1", manifest, pyproject)

    assert json.loads(manifest.read_text(encoding="utf-8"))["version"] == "1.0.1"
    assert 'version = "1.0.1"' in pyproject.read_text(encoding="utf-8")
