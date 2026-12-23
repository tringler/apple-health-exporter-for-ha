"""Readable Activity Move Mode labels."""

from __future__ import annotations

ACTIVITY_MOVE_MODE_OPTIONS = ["Active Energy", "Move Time", "Unknown"]

_MOVE_MODE_LABELS = {
    1.0: "Active Energy",
    2.0: "Move Time",
}


def activity_move_mode_state(value: float) -> str:
    """Return the Activity Move Mode label for a HealthKit enum value."""
    return _MOVE_MODE_LABELS.get(value, "Unknown")
