"""Numeric Activity ring attributes."""

from __future__ import annotations

from .sync_models import MetricSample


def activity_ring_number(sample: MetricSample | None, key: str) -> float | None:
    """Return one numeric ring attribute, or None when it is missing."""
    if sample is None:
        return None
    value = sample.attributes.get(key)
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        return None
    return float(value)
