"""Readable progesterone test result labels."""

from __future__ import annotations

PROGESTERONE_TEST_RESULT_OPTIONS = [
    "Negative",
    "Positive",
    "Indeterminate",
    "Unknown",
]

_PROGESTERONE_TEST_RESULT_LABELS = {
    1.0: "Negative",
    2.0: "Positive",
    3.0: "Indeterminate",
}


def progesterone_test_result_state(value: float) -> str:
    """Return the progesterone test result label for a HealthKit enum value."""
    return _PROGESTERONE_TEST_RESULT_LABELS.get(value, "Unknown")
