"""Activity ring completion percent from synced metrics."""

from __future__ import annotations

from .activity_ring_goal import activity_ring_goal
from .activity_ring_metrics_achieved import activity_ring_metrics_achieved
from .round_health_value import round_health_value
from .sync_models import MetricSample


def activity_ring_metrics_percent(
    metrics: dict[str, MetricSample], ring: str
) -> float | None:
    """Return how much of one Activity ring goal is already reached."""
    achieved = activity_ring_metrics_achieved(metrics, ring)
    goal = activity_ring_goal(metrics.get("activitySummary"), ring)
    if achieved is None or goal is None or goal == 0:
        return None
    return round_health_value((achieved / goal) * 100.0)
