"""Readable Activity Rings sensor state."""

from __future__ import annotations

from .activity_ring_number import activity_ring_number
from .format_ring_number import format_ring_number
from .sync_models import MetricSample


def activity_rings_state(sample: MetricSample) -> str | float:
    """Return today's ring progress, or the closed-ring count for older payloads."""
    attributes = sample.attributes
    move_unit = attributes.get("move_unit")
    move = activity_ring_number(sample, "move")
    move_goal = activity_ring_number(sample, "move_goal")
    exercise = activity_ring_number(sample, "exercise")
    exercise_goal = activity_ring_number(sample, "exercise_goal")
    stand = activity_ring_number(sample, "stand")
    stand_goal = activity_ring_number(sample, "stand_goal")
    if (
        not isinstance(move_unit, str)
        or not move_unit
        or move is None
        or move_goal is None
        or exercise is None
        or exercise_goal is None
        or stand is None
        or stand_goal is None
    ):
        return sample.value
    return (
        f"{format_ring_number(move, move_unit)}/{format_ring_number(move_goal, move_unit)} {move_unit}, "
        f"{format_ring_number(exercise, 'min')}/{format_ring_number(exercise_goal, 'min')} min, "
        f"{format_ring_number(stand, 'h', 'appleStandHour')}/{format_ring_number(stand_goal, 'h', 'appleStandHour')} h"
    )
