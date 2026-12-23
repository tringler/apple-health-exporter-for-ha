"""Activity ring device classes."""

from __future__ import annotations

from homeassistant.components.sensor import SensorDeviceClass

from .activity_ring_unit import activity_ring_unit
from .sync_models import MetricSample


def activity_ring_device_class(
    sample: MetricSample | None, ring: str
) -> SensorDeviceClass | None:
    """Return the device class that matches one Activity ring unit."""
    unit = activity_ring_unit(sample, ring)
    if unit == "kcal":
        return SensorDeviceClass.ENERGY
    if unit in {"min", "h"}:
        return SensorDeviceClass.DURATION
    return None
