"""Readable cervical mucus quality labels."""

from __future__ import annotations

CERVICAL_MUCUS_QUALITY_OPTIONS = [
    "Dry",
    "Sticky",
    "Creamy",
    "Watery",
    "Egg White",
    "Unknown",
]

_CERVICAL_MUCUS_QUALITY_LABELS = {
    1.0: "Dry",
    2.0: "Sticky",
    3.0: "Creamy",
    4.0: "Watery",
    5.0: "Egg White",
}


def cervical_mucus_quality_state(value: float) -> str:
    """Return the cervical mucus quality label for a HealthKit enum value."""
    return _CERVICAL_MUCUS_QUALITY_LABELS.get(value, "Unknown")
