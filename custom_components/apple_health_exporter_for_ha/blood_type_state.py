"""Readable blood type labels."""

from __future__ import annotations

BLOOD_TYPE_OPTIONS = [
    "A+",
    "A-",
    "B+",
    "B-",
    "AB+",
    "AB-",
    "O+",
    "O-",
    "Unknown",
]

_BLOOD_TYPE_LABELS = {
    1.0: "A+",
    2.0: "A-",
    3.0: "B+",
    4.0: "B-",
    5.0: "AB+",
    6.0: "AB-",
    7.0: "O+",
    8.0: "O-",
}


def blood_type_state(value: float) -> str:
    """Return the blood type label for a HealthKit enum value."""
    return _BLOOD_TYPE_LABELS.get(value, "Unknown")
