"""Enum options for labeled Apple Health metric sensors."""

from __future__ import annotations

from .activity_move_mode_state import ACTIVITY_MOVE_MODE_OPTIONS
from .biological_sex_state import BIOLOGICAL_SEX_OPTIONS
from .wheelchair_use_state import WHEELCHAIR_USE_OPTIONS

_METRIC_SENSOR_OPTIONS = {
    "activityMoveMode": ACTIVITY_MOVE_MODE_OPTIONS,
    "biologicalSex": BIOLOGICAL_SEX_OPTIONS,
    "wheelchairUse": WHEELCHAIR_USE_OPTIONS,
}


def metric_sensor_options(metric_id: str) -> list[str] | None:
    """Return enum options for one metric, or None when the sensor is not an enum."""
    return _METRIC_SENSOR_OPTIONS.get(metric_id)
