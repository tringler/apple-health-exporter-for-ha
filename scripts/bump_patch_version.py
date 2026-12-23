"""Bump the patch part of a release version."""

from __future__ import annotations

from parse_release_version import parse_release_version


def bump_patch_version(version: str) -> str:
    """Return the next patch version."""
    major, minor, patch = parse_release_version(version)
    return f"{major}.{minor}.{patch + 1}"
