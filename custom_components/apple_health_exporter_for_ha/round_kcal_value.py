"""Round kilocalorie readings to whole numbers."""

from __future__ import annotations

from .round_whole_number import round_whole_number


def round_kcal_value(value: float) -> float:
    """Return a kilocalorie reading rounded to a whole number."""
    return round_whole_number(value)
