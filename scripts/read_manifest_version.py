"""Read the integration version from manifest.json."""

from __future__ import annotations

import json
from pathlib import Path


def read_manifest_version(path: Path) -> str:
    """Return the version field from the integration manifest."""
    data = json.loads(path.read_text(encoding="utf-8"))
    version = data.get("version")
    if not isinstance(version, str) or not version:
        raise ValueError("manifest.json is missing a version")
    return version
