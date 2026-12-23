# File: test_next_release_version.py
# Description: Tests that each main push gets a new unused release version.

"""Release version selection tests."""

from __future__ import annotations

import pytest

from next_release_version import next_release_version


def test_next_release_version_keeps_an_unused_manifest_version() -> None:
    """A manifest version without a tag is released as-is."""
    assert next_release_version("1.1.0", {"1.0.0"}) == "1.1.0"


def test_next_release_version_bumps_patch_when_tag_exists() -> None:
    """An already released manifest version becomes the next patch."""
    assert next_release_version("1.0.0", {"1.0.0"}) == "1.0.1"


def test_next_release_version_skips_existing_patch_tags() -> None:
    """Patch bumps continue until the version is unused."""
    assert next_release_version("1.0.0", {"1.0.0", "1.0.1"}) == "1.0.2"


def test_next_release_version_rejects_invalid_versions() -> None:
    """Release versions must be three numeric parts."""
    with pytest.raises(ValueError, match="three numeric parts"):
        next_release_version("1.0", set())
