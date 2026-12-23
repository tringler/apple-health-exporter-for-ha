"""Default enablement for Apple Health metric sensors."""

from __future__ import annotations

from .default_metric_ids import DEFAULT_METRIC_IDS


def metric_enabled_by_default(metric_id: str) -> bool:
    """Return True when the metric belongs to the common default set."""
    return metric_id in DEFAULT_METRIC_IDS
