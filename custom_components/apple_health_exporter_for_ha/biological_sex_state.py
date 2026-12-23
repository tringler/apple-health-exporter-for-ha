"""Readable Biological Sex labels."""

from __future__ import annotations

BIOLOGICAL_SEX_OPTIONS = ["Female", "Male", "Other", "Unknown"]

_BIOLOGICAL_SEX_LABELS = {
    1.0: "Female",
    2.0: "Male",
    3.0: "Other",
}


def biological_sex_state(value: float) -> str:
    """Return the Biological Sex label for a HealthKit enum value."""
    return _BIOLOGICAL_SEX_LABELS.get(value, "Unknown")
