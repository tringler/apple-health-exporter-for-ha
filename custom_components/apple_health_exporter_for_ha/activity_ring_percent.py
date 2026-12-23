"""Activity ring completion percent."""

from __future__ import annotations

from .activity_ring_achieved import activity_ring_achieved
from .activity_ring_goal import activity_ring_goal
from .round_health_value import round_health_value
from .sync_models import MetricSample


def activity_ring_percent(sample: MetricSample | None, ring: str) -> float | None:
    """Return how much of one Activity ring goal is already reached."""
    achieved = activity_ring_achieved(sample, ring)
    goal = activity_ring_goal(sample, ring)
    if achieved is None or goal is None or goal == 0:
        return None
    return round_health_value((achieved / goal) * 100.0)
