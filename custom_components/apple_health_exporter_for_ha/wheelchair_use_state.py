"""Readable Wheelchair Use labels."""

from __future__ import annotations

WHEELCHAIR_USE_OPTIONS = ["No", "Yes", "Unknown"]

_WHEELCHAIR_USE_LABELS = {
    1.0: "No",
    2.0: "Yes",
}


def wheelchair_use_state(value: float) -> str:
    """Return the Wheelchair Use label for a HealthKit enum value."""
    return _WHEELCHAIR_USE_LABELS.get(value, "Unknown")
