"""Readable pregnancy test result labels."""

from __future__ import annotations

PREGNANCY_TEST_RESULT_OPTIONS = [
    "Negative",
    "Positive",
    "Indeterminate",
    "Unknown",
]

_PREGNANCY_TEST_RESULT_LABELS = {
    1.0: "Negative",
    2.0: "Positive",
    3.0: "Indeterminate",
}


def pregnancy_test_result_state(value: float) -> str:
    """Return the pregnancy test result label for a HealthKit enum value."""
    return _PREGNANCY_TEST_RESULT_LABELS.get(value, "Unknown")
