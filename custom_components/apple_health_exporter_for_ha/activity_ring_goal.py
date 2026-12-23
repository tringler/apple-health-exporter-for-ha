"""Activity ring goals."""

from __future__ import annotations

from .activity_ring_number import activity_ring_number
from .sync_models import MetricSample

_RING_GOAL_KEYS = {
    "move": "move_goal",
    "exercise": "exercise_goal",
    "stand": "stand_goal",
}


def activity_ring_goal(sample: MetricSample | None, ring: str) -> float | None:
    """Return today's goal for one Activity ring."""
    key = _RING_GOAL_KEYS.get(ring)
    if key is None:
        return None
    return activity_ring_number(sample, key)
