"""Readable contraceptive labels."""

from __future__ import annotations

CONTRACEPTIVE_OPTIONS = [
    "Unspecified",
    "Implant",
    "Injection",
    "Intrauterine Device",
    "Intravaginal Ring",
    "Oral",
    "Patch",
    "Unknown",
]

_CONTRACEPTIVE_LABELS = {
    1.0: "Unspecified",
    2.0: "Implant",
    3.0: "Injection",
    4.0: "Intrauterine Device",
    5.0: "Intravaginal Ring",
    6.0: "Oral",
    7.0: "Patch",
}


def contraceptive_state(value: float) -> str:
    """Return the contraceptive label for a HealthKit enum value."""
    return _CONTRACEPTIVE_LABELS.get(value, "Unknown")
