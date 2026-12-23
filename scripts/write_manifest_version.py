"""Write the integration version to manifest.json."""

from __future__ import annotations

import re
from pathlib import Path

_VERSION_FIELD = re.compile(r'"version":\s*"[^"]+"')


def write_manifest_version(path: Path, version: str) -> None:
    """Store the release version in the integration manifest."""
    text = path.read_text(encoding="utf-8")
    updated, count = _VERSION_FIELD.subn(f'"version": "{version}"', text, count=1)
    if count != 1:
        raise ValueError("manifest.json is missing a version")
    path.write_text(updated, encoding="utf-8")
