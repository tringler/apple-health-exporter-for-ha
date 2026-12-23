"""Detect Apple Health metrics that should appear as labeled enums."""

from __future__ import annotations

from .metric_enum_kind import metric_enum_kind


def metric_is_enum(metric_id: str) -> bool:
    """Return True when the metric uses readable HealthKit labels."""
    return metric_enum_kind(metric_id) is not None
