"""Readable reference sex labels."""

from __future__ import annotations

REFERENCE_SEX_OPTIONS = ["Female", "Male", "Unknown"]

_REFERENCE_SEX_LABELS = {
    1.0: "Female",
    2.0: "Male",
}


def reference_sex_state(value: float) -> str:
    """Return the reference sex label for a HealthKit enum value."""
    return _REFERENCE_SEX_LABELS.get(value, "Unknown")
