"""Convert sleep minutes to hours."""

from __future__ import annotations

from .round_health_value import round_health_value


def sleep_hours(minutes: float) -> float:
    """Return sleep duration in hours."""
    return round_health_value(minutes / 60.0)
