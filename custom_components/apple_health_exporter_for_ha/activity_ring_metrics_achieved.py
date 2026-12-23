"""Achieved Activity ring values from synced metrics."""

from __future__ import annotations

from .activity_ring_achieved import activity_ring_achieved
from .activity_ring_fallback_metric_id import activity_ring_fallback_metric_id
from .sync_models import MetricSample


def activity_ring_metrics_achieved(
    metrics: dict[str, MetricSample], ring: str
) -> float | None:
    """Return today's achieved value for one Activity ring."""
    achieved = activity_ring_achieved(metrics.get("activitySummary"), ring)
    if achieved is not None:
        return achieved
    metric_id = activity_ring_fallback_metric_id(metrics, ring)
    if metric_id is None:
        return None
    fallback = metrics.get(metric_id)
    if fallback is None:
        return None
    return fallback.value
