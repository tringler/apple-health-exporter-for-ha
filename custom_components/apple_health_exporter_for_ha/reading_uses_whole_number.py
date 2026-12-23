"""Decide whether one Health reading should be a whole number."""

from __future__ import annotations

from .metric_uses_whole_number import metric_uses_whole_number
from .unit_uses_whole_number import unit_uses_whole_number


def reading_uses_whole_number(metric_id: str, unit: str | None) -> bool:
    """Return True when the metric or its unit is stored without decimals."""
    if metric_uses_whole_number(metric_id):
        return True
    return unit_uses_whole_number(unit)
