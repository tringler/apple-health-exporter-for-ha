"""Readable ovulation test result labels."""

from __future__ import annotations

OVULATION_TEST_RESULT_OPTIONS = [
    "Negative",
    "Luteinizing Hormone Surge",
    "Indeterminate",
    "Estrogen Surge",
    "Unknown",
]

_OVULATION_TEST_RESULT_LABELS = {
    1.0: "Negative",
    2.0: "Luteinizing Hormone Surge",
    3.0: "Indeterminate",
    4.0: "Estrogen Surge",
}


def ovulation_test_result_state(value: float) -> str:
    """Return the ovulation test result label for a HealthKit enum value."""
    return _OVULATION_TEST_RESULT_LABELS.get(value, "Unknown")
