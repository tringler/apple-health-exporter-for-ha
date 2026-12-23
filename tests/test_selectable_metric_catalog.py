# File: test_selectable_metric_catalog.py
# Description: Tests the Home Assistant catalog of selectable Apple Health metrics.

"""Selectable metric catalog tests."""

from __future__ import annotations

from custom_components.apple_health_exporter_for_ha.metric_catalog_aggregation import (
    metric_catalog_aggregation,
)
from custom_components.apple_health_exporter_for_ha.metric_catalog_unit import (
    metric_catalog_unit,
)
from custom_components.apple_health_exporter_for_ha.metric_display_name import (
    metric_display_name,
)
from custom_components.apple_health_exporter_for_ha.selectable_metric_catalog import (
    SELECTABLE_METRICS,
)
from custom_components.apple_health_exporter_for_ha.selectable_metric_sensor_ids import (
    selectable_metric_sensor_ids,
)


def test_catalog_covers_phone_metrics_and_newer_ios_types() -> None:
    """The catalog includes the current phone types and later iOS additions."""
    assert "stepCount" in SELECTABLE_METRICS
    assert "headache" in SELECTABLE_METRICS
    assert "heartRateVariabilityRMSSD" in SELECTABLE_METRICS
    assert "bleedingAfterMenopause" in SELECTABLE_METRICS
    assert "menopausalState" in SELECTABLE_METRICS
    assert "hipCircumference" in SELECTABLE_METRICS
    assert "referenceSex" in SELECTABLE_METRICS
    assert "workouts" not in SELECTABLE_METRICS
    assert "clinicalAllergy" not in SELECTABLE_METRICS
    assert "visionPrescription" not in SELECTABLE_METRICS
    assert len(SELECTABLE_METRICS) >= 204


def test_metric_sensor_ids_skip_dedicated_optional_types() -> None:
    """Sexual activity and menstrual flow keep their dedicated sensors."""
    sensor_ids = selectable_metric_sensor_ids()
    assert "sleep" in sensor_ids
    assert "activitySummary" in sensor_ids
    assert "sexualActivity" not in sensor_ids
    assert "menstrualFlow" not in sensor_ids
    assert sensor_ids <= set(SELECTABLE_METRICS)


def test_catalog_lookups_return_name_aggregation_and_unit() -> None:
    """Lookups return the iPhone catalog metadata used before the first sync."""
    assert metric_display_name("headache") == "Headache"
    assert metric_catalog_aggregation("headache") == "categoryLatest"
    assert metric_catalog_unit("headache") == ""
    assert metric_display_name("dietaryVitaminC") == "Dietary Vitamin C"
    assert metric_display_name("dietaryVitaminB12") == "Dietary Vitamin B12"
    assert metric_display_name("heartRateVariabilityRMSSD") == (
        "Heart Rate Variability RMSSD"
    )
    assert metric_catalog_aggregation("dietaryVitaminC") == "sumToday"
    assert metric_catalog_unit("dietaryVitaminC") == "mg"
    assert metric_display_name("unknownMetric") == "unknownMetric"
    assert metric_catalog_aggregation("unknownMetric") == "latest"
    assert metric_catalog_unit("unknownMetric") == ""
