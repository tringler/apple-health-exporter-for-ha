"""Catalog metadata for labeled Apple Health enum sensors."""

from __future__ import annotations

from homeassistant.components.sensor import SensorDeviceClass

from .metric_catalog import MetricCatalogEntry


def metric_enum_catalog_entry(metric_id: str) -> MetricCatalogEntry:
    """Return enum sensor metadata with no unit and no measurement state class."""
    return MetricCatalogEntry(
        translation_key=metric_id,
        device_class=SensorDeviceClass.ENUM,
        state_class=None,
        unit=None,
        unit_class=None,
        icon="mdi:heart-pulse",
        has_sum=False,
        has_mean=False,
    )
