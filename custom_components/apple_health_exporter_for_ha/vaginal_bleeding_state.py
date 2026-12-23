"""Readable vaginal bleeding labels."""

from __future__ import annotations

VAGINAL_BLEEDING_OPTIONS = [
    "Unspecified",
    "Light",
    "Medium",
    "Heavy",
    "None",
    "Unknown",
]

_VAGINAL_BLEEDING_LABELS = {
    1.0: "Unspecified",
    2.0: "Light",
    3.0: "Medium",
    4.0: "Heavy",
    5.0: "None",
}


def vaginal_bleeding_state(value: float) -> str:
    """Return the vaginal bleeding label for a HealthKit enum value."""
    return _VAGINAL_BLEEDING_LABELS.get(value, "Unknown")
