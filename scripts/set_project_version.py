"""Write one release version to the project version files."""

from __future__ import annotations

from pathlib import Path

from write_manifest_version import write_manifest_version
from write_pyproject_version import write_pyproject_version


def set_project_version(version: str, manifest: Path, pyproject: Path) -> None:
    """Keep manifest.json and pyproject.toml on the same release version."""
    write_manifest_version(manifest, version)
    write_pyproject_version(pyproject, version)
