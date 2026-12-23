"""Choose the next unused GitHub release version."""

from __future__ import annotations

from bump_patch_version import bump_patch_version
from parse_release_version import parse_release_version


def next_release_version(current: str, existing_tags: set[str]) -> str:
    """Return the manifest version, or the next unused patch if it is tagged."""
    parse_release_version(current)
    candidate = current
    while candidate in existing_tags:
        candidate = bump_patch_version(candidate)
    return candidate
