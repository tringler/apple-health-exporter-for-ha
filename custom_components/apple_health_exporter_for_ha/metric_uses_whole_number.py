"""Detect metrics whose unit is shared with decimal readings."""

from __future__ import annotations

_WHOLE_NUMBER_METRICS = frozenset(
    {
        "appleStandHour",
        "distanceCrossCountrySkiing",
        "distanceCycling",
        "distanceDownhillSnowSports",
        "distancePaddleSports",
        "distanceRowing",
        "distanceSkatingSports",
        "distanceSwimming",
        "distanceWalkingRunning",
        "distanceWheelchair",
        "sixMinuteWalkTestDistance",
    }
)


def metric_uses_whole_number(metric_id: str) -> bool:
    """Return True when this metric is stored without decimal places."""
    return metric_id in _WHOLE_NUMBER_METRICS
