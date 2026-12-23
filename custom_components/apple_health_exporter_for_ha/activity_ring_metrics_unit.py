"""Activity ring units from synced metrics."""

from __future__ import annotations

from .activity_ring_unit import activity_ring_unit
from .sync_models import MetricSample


def activity_ring_metrics_unit(
    metrics: dict[str, MetricSample], ring: str
) -> str | None:
    """Return the unit for one Activity ring."""
    unit = activity_ring_unit(metrics.get("activitySummary"), ring)
    if unit is not None:
        return unit
    if ring != "move":
        return None
    move_mode = metrics.get("activityMoveMode")
    if move_mode is not None and move_mode.value == 2.0:
        return "min"
    if metrics.get("activeEnergyBurned") is not None or move_mode is not None:
        return "kcal"
    return None
