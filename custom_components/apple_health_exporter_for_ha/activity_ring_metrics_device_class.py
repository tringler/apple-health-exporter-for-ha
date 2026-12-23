"""Activity ring device classes from synced metrics."""

from __future__ import annotations

from homeassistant.components.sensor import SensorDeviceClass

from .activity_ring_metrics_unit import activity_ring_metrics_unit
from .sync_models import MetricSample


def activity_ring_metrics_device_class(
    metrics: dict[str, MetricSample], ring: str
) -> SensorDeviceClass | None:
    """Return the device class that matches one Activity ring unit."""
    unit = activity_ring_metrics_unit(metrics, ring)
    if unit == "kcal":
        return SensorDeviceClass.ENERGY
    if unit in {"min", "h"}:
        return SensorDeviceClass.DURATION
    return None
