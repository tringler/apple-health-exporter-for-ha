"""Fallback catalog metadata for Apple Health metrics without a dedicated entry."""

from __future__ import annotations

from homeassistant.components.sensor import SensorStateClass

from .const import SUM_AGGREGATIONS
from .health_display_unit import health_display_unit
from .metric_catalog import MetricCatalogEntry, unit_class_for
from .metric_device_class_for_unit import metric_device_class_for_unit
from .metric_enum_catalog_entry import metric_enum_catalog_entry
from .metric_is_enum import metric_is_enum


def generic_metric_catalog_entry(
    metric_id: str, aggregation: str, unit: str
) -> MetricCatalogEntry:
    """Return generic sensor metadata, including enum and unit device classes."""
    if metric_is_enum(metric_id):
        return metric_enum_catalog_entry(metric_id)
    display_unit = health_display_unit(metric_id, aggregation, unit)
    is_sum = aggregation in SUM_AGGREGATIONS
    state_class = SensorStateClass.TOTAL if is_sum else SensorStateClass.MEASUREMENT
    return MetricCatalogEntry(
        translation_key=metric_id,
        device_class=metric_device_class_for_unit(display_unit),
        state_class=state_class,
        unit=display_unit or None,
        unit_class=unit_class_for(display_unit),
        icon="mdi:heart-pulse",
        has_sum=is_sum,
        has_mean=not is_sum,
    )
