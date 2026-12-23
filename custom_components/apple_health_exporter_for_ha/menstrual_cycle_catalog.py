"""Sensor metadata for menstrual cycle entities."""

from __future__ import annotations

from homeassistant.components.sensor import SensorDeviceClass, SensorStateClass
from homeassistant.const import UnitOfTime

from .metric_catalog import MetricCatalogEntry

LAST_MENSTRUAL_CYCLE_DURATION = MetricCatalogEntry(
    translation_key="last_menstrual_cycle_duration",
    device_class=SensorDeviceClass.DURATION,
    state_class=SensorStateClass.MEASUREMENT,
    unit=UnitOfTime.DAYS,
    unit_class="duration",
    icon="mdi:calendar-sync",
    has_sum=False,
    has_mean=False,
)
LAST_PERIOD_START = MetricCatalogEntry(
    translation_key="last_period_start",
    device_class=SensorDeviceClass.TIMESTAMP,
    state_class=None,
    unit=None,
    unit_class=None,
    icon="mdi:calendar-heart",
    has_sum=False,
    has_mean=False,
)
