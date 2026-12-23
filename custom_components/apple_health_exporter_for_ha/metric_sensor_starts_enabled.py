"""Startup enablement for Apple Health metric sensors."""

from __future__ import annotations

from .coordinator import AppleHealthConfigEntry
from .enable_sensors_with_data_enabled import enable_sensors_with_data_enabled
from .metric_enabled_by_default import metric_enabled_by_default


def metric_sensor_starts_enabled(
    entry: AppleHealthConfigEntry, metric_id: str, has_data: bool = False
) -> bool:
    """Return True for default metrics, or optional metrics that already have data."""
    if metric_enabled_by_default(metric_id):
        return True
    return enable_sensors_with_data_enabled(entry) and has_data
