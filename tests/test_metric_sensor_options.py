# File: test_metric_sensor_options.py
# Description: Tests enum options for labeled Apple Health metric sensors.

"""Metric sensor option tests."""

from __future__ import annotations

from custom_components.apple_health_exporter_for_ha.metric_sensor_options import metric_sensor_options


def test_metric_sensor_options_for_labeled_enums() -> None:
    """Labeled Health enums expose their readable sensor options."""
    assert metric_sensor_options("activityMoveMode") == [
        "Active Energy",
        "Move Time",
        "Unknown",
    ]
    assert metric_sensor_options("biologicalSex") == [
        "Female",
        "Male",
        "Other",
        "Unknown",
    ]
    assert metric_sensor_options("wheelchairUse") == [
        "No",
        "Yes",
        "Unknown",
    ]
    assert metric_sensor_options("sexualActivity") is None



def test_metric_sensor_options_are_absent_for_numeric_metrics() -> None:
    """Ordinary numeric metrics have no enum options."""
    assert metric_sensor_options("stepCount") is None
