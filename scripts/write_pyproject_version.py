"""Write the project version to pyproject.toml."""

from __future__ import annotations

import re
from pathlib import Path

_VERSION_LINE = re.compile(r'^version = "[^"]+"$', re.MULTILINE)


def write_pyproject_version(path: Path, version: str) -> None:
    """Store the release version in pyproject.toml."""
    text = path.read_text(encoding="utf-8")
    updated, count = _VERSION_LINE.subn(f'version = "{version}"', text, count=1)
    if count != 1:
        raise ValueError("pyproject.toml is missing a version")
    path.write_text(updated, encoding="utf-8")
