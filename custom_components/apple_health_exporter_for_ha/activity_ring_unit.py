"""Activity ring units."""

from __future__ import annotations

from .sync_models import MetricSample

_FIXED_UNITS = {
    "exercise": "min",
    "stand": "h",
}


def activity_ring_unit(sample: MetricSample | None, ring: str) -> str | None:
    """Return the unit for one Activity ring."""
    if ring in _FIXED_UNITS:
        return _FIXED_UNITS[ring]
    if ring != "move" or sample is None:
        return None
    unit = sample.attributes.get("move_unit")
    if not isinstance(unit, str) or not unit:
        return None
    return unit
