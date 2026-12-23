"""Parse a three-part release version."""

from __future__ import annotations


def parse_release_version(version: str) -> tuple[int, int, int]:
    """Return major, minor, and patch from a version such as 1.0.0."""
    parts = version.split(".")
    if len(parts) != 3 or not all(part.isdigit() for part in parts):
        raise ValueError("Release version must have three numeric parts")
    return int(parts[0]), int(parts[1]), int(parts[2])
