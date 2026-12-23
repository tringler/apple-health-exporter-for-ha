"""Readable Fitzpatrick skin type labels."""

from __future__ import annotations

FITZPATRICK_SKIN_TYPE_OPTIONS = ["I", "II", "III", "IV", "V", "VI", "Unknown"]

_FITZPATRICK_SKIN_TYPE_LABELS = {
    1.0: "I",
    2.0: "II",
    3.0: "III",
    4.0: "IV",
    5.0: "V",
    6.0: "VI",
}


def fitzpatrick_skin_type_state(value: float) -> str:
    """Return the Fitzpatrick skin type label for a HealthKit enum value."""
    return _FITZPATRICK_SKIN_TYPE_LABELS.get(value, "Unknown")
