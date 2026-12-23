"""Readable presence labels for mood and sleep changes."""

from __future__ import annotations

CATEGORY_PRESENCE_OPTIONS = ["Present", "Not Present", "Unknown"]

_CATEGORY_PRESENCE_LABELS = {
    0.0: "Present",
    1.0: "Not Present",
}


def category_presence_state(value: float) -> str:
    """Return the presence label for a HealthKit enum value."""
    return _CATEGORY_PRESENCE_LABELS.get(value, "Unknown")
