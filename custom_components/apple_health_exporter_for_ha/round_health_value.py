"""Round Health readings to two decimal places."""

from __future__ import annotations


def round_health_value(value: float) -> float:
    """Return a Health reading rounded to two decimal places."""
    return round(float(value), 2)
