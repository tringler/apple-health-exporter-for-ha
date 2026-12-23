"""Fallback metric ids for Activity rings."""

from __future__ import annotations

from .sync_models import MetricSample

_FALLBACK_IDS = {
    "exercise": "appleExerciseTime",
    "stand": "appleStandHour",
}


def activity_ring_fallback_metric_id(
    metrics: dict[str, MetricSample], ring: str
) -> str | None:
    """Return the metric id that can fill one ring when summary attributes are missing."""
    if ring in _FALLBACK_IDS:
        return _FALLBACK_IDS[ring]
    if ring != "move":
        return None
    move_mode = metrics.get("activityMoveMode")
    if move_mode is not None and move_mode.value == 2.0:
        return "appleMoveTime"
    return "activeEnergyBurned"
