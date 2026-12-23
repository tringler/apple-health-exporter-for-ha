"""Readable appetite change labels."""

from __future__ import annotations

APPETITE_CHANGES_OPTIONS = [
    "Unspecified",
    "No Change",
    "Decreased",
    "Increased",
    "Unknown",
]

_APPETITE_CHANGES_LABELS = {
    0.0: "Unspecified",
    1.0: "No Change",
    2.0: "Decreased",
    3.0: "Increased",
}


def appetite_changes_state(value: float) -> str:
    """Return the appetite change label for a HealthKit enum value."""
    return _APPETITE_CHANGES_LABELS.get(value, "Unknown")
