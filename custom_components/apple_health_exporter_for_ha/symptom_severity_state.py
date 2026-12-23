"""Readable symptom severity labels."""

from __future__ import annotations

SYMPTOM_SEVERITY_OPTIONS = [
    "Unspecified",
    "Not Present",
    "Mild",
    "Moderate",
    "Severe",
    "Unknown",
]

_SYMPTOM_SEVERITY_LABELS = {
    0.0: "Unspecified",
    1.0: "Not Present",
    2.0: "Mild",
    3.0: "Moderate",
    4.0: "Severe",
}


def symptom_severity_state(value: float) -> str:
    """Return the symptom severity label for a HealthKit enum value."""
    return _SYMPTOM_SEVERITY_LABELS.get(value, "Unknown")
