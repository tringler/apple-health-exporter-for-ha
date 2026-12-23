"""Native sensor values for Apple Health metrics."""

from __future__ import annotations

from .activity_rings_state import activity_rings_state
from .metric_enum_state import metric_enum_state
from .round_health_reading import round_health_reading
from .sync_models import MetricSample


def metric_native_value(sample: MetricSample) -> str | float:
    """Return the sensor state for one synced metric."""
    if sample.id == "activitySummary":
        return activity_rings_state(sample)
    enum_state = metric_enum_state(sample.id, sample.value)
    if enum_state is not None:
        return enum_state
    return round_health_reading(sample.value, sample.unit, sample.id)
