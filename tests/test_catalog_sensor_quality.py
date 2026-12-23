# File: test_catalog_sensor_quality.py
# Description: Tests readable names, units, and device classes for catalog sensors.

"""Catalog sensor quality tests."""

from __future__ import annotations

from custom_components.apple_health_exporter_for_ha.metric_catalog import catalog_entry_for
from custom_components.apple_health_exporter_for_ha.metric_catalog_aggregation import (
    metric_catalog_aggregation,
)
from custom_components.apple_health_exporter_for_ha.metric_catalog_unit import (
    metric_catalog_unit,
)
from custom_components.apple_health_exporter_for_ha.metric_display_name import (
    metric_display_name,
)
from custom_components.apple_health_exporter_for_ha.metric_sensor_display_name import (
    metric_sensor_display_name,
)
from custom_components.apple_health_exporter_for_ha.selectable_metric_catalog import (
    SELECTABLE_METRICS,
)
from custom_components.apple_health_exporter_for_ha.selectable_metric_sensor_ids import (
    selectable_metric_sensor_ids,
)
from homeassistant.components.sensor import SensorDeviceClass


def test_catalog_names_are_readable() -> None:
    """Catalog names avoid HealthKit identifier fragments."""
    assert metric_display_name("dietaryVitaminB12") == "Dietary Vitamin B12"
    assert metric_display_name("dietaryVitaminB6") == "Dietary Vitamin B6"
    assert metric_display_name("heartRateVariabilityRMSSD") == (
        "Heart Rate Variability RMSSD"
    )
    assert metric_display_name("forcedExpiratoryVolume1") == (
        "Forced Expiratory Volume"
    )
    for metric_id, (name, _aggregation, _unit) in SELECTABLE_METRICS.items():
        assert " B 1 2" not in name
        assert " B 6" not in name
        assert "R M S S D" not in name
        assert name != metric_id
    assert (
        metric_sensor_display_name(
            "heartRateVariabilityRMSSD", "Heart Rate Variability R M S S D"
        )
        == "Heart Rate Variability RMSSD"
    )
    assert metric_sensor_display_name("futureMetric", "Future Metric") == "Future Metric"
    assert metric_sensor_display_name("futureMetric", None) == "futureMetric"


def test_catalog_units_are_not_generic_count_or_value() -> None:
    """Every selectable metric uses a real unit or no unit for labels."""
    for metric_id in selectable_metric_sensor_ids():
        unit = metric_catalog_unit(metric_id)
        assert unit not in {"count", "value", "mode"}
        entry = catalog_entry_for(
            metric_id,
            metric_catalog_aggregation(metric_id),
            unit,
        )
        assert entry.unit not in {"count", "value", "mode"}


def test_generic_quantity_sensors_get_matching_device_classes() -> None:
    """Catalog quantities keep the Home Assistant device class for their unit."""
    temperature = catalog_entry_for("waterTemperature", "latest", "°C")
    distance = catalog_entry_for("underwaterDepth", "latest", "m")
    speed = catalog_entry_for("cyclingSpeed", "latest", "m/s")
    power = catalog_entry_for("cyclingPower", "latest", "W")
    energy = catalog_entry_for("dietaryEnergyConsumed", "sumToday", "kcal")
    headache = catalog_entry_for("headache", "categoryLatest", "")
    blood_type = catalog_entry_for("bloodType", "characteristic", "")
    assert temperature.device_class == SensorDeviceClass.TEMPERATURE
    assert distance.device_class == SensorDeviceClass.DISTANCE
    assert speed.device_class == SensorDeviceClass.SPEED
    assert power.device_class == SensorDeviceClass.POWER
    assert energy.device_class == SensorDeviceClass.ENERGY
    assert headache.device_class == SensorDeviceClass.ENUM
    assert headache.unit is None
    assert blood_type.device_class == SensorDeviceClass.ENUM
