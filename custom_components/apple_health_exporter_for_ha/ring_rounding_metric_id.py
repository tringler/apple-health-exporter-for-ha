"""Metric ids used when rounding Activity ring readings."""

from __future__ import annotations


def ring_rounding_metric_id(ring: str) -> str:
    """Return the metric id that decides whole-number rounding for one ring."""
    if ring == "stand":
        return "appleStandHour"
    return ""
