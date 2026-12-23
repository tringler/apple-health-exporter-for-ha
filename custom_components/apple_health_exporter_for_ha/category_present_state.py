"""Readable labels for HealthKit category events that only record presence."""

from __future__ import annotations

CATEGORY_PRESENT_OPTIONS = ["Present", "Unknown"]

_CATEGORY_PRESENT_LABELS = {
    0.0: "Present",
}


def category_present_state(value: float) -> str:
    """Return Present when a HealthKit not-applicable category sample exists."""
    return _CATEGORY_PRESENT_LABELS.get(value, "Unknown")
