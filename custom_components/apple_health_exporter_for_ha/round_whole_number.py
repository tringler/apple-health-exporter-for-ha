"""Round Health readings to whole numbers."""

from __future__ import annotations


def round_whole_number(value: float) -> float:
    """Return a Health reading rounded to a whole number."""
    return float(round(float(value)))
