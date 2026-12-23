"""Native sensor values for Apple Health metrics."""

from __future__ import annotations

from .activity_move_mode_state import activity_move_mode_state
from .activity_rings_state import activity_rings_state
from .biological_sex_state import biological_sex_state
from .sync_models import MetricSample
from .wheelchair_use_state import wheelchair_use_state


def metric_native_value(sample: MetricSample) -> str | float:
    """Return the sensor state for one synced metric."""
    if sample.id == "activityMoveMode":
        return activity_move_mode_state(sample.value)
    if sample.id == "biologicalSex":
        return biological_sex_state(sample.value)
    if sample.id == "wheelchairUse":
        return wheelchair_use_state(sample.value)
    if sample.id == "activitySummary":
        return activity_rings_state(sample)
    return sample.value
