"""Startup enablement for Apple Health metric sensors."""

from __future__ import annotations

from .coordinator import AppleHealthConfigEntry
from .enable_sensors_with_data_enabled import enable_sensors_with_data_enabled
from .metric_enabled_by_default import metric_enabled_by_default


def metric_sensor_starts_enabled(
    entry: AppleHealthConfigEntry, metric_id: str
) -> bool:
    """Return True for default metrics or when every sensor with data is enabled."""
    if enable_sensors_with_data_enabled(entry):
        return True
    return metric_enabled_by_default(metric_id)
