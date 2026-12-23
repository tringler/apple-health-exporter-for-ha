"""Readable menopausal state labels."""

from __future__ import annotations

MENOPAUSAL_STATE_OPTIONS = [
    "Menopause",
    "Perimenopause",
    "None",
    "Unknown",
]

_MENOPAUSAL_STATE_LABELS = {
    1.0: "Menopause",
    2.0: "Perimenopause",
    3.0: "None",
}


def menopausal_state(value: float) -> str:
    """Return the menopausal state label for a HealthKit enum value."""
    return _MENOPAUSAL_STATE_LABELS.get(value, "Unknown")
