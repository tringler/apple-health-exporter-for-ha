"""Round one Health reading according to its unit."""

from __future__ import annotations

from .reading_uses_whole_number import reading_uses_whole_number
from .round_health_value import round_health_value
from .round_whole_number import round_whole_number


def round_health_reading(value: float, unit: str, metric_id: str = "") -> float:
    """Return a Health reading rounded for its unit."""
    if reading_uses_whole_number(metric_id, unit):
        return round_whole_number(value)
    return round_health_value(value)
