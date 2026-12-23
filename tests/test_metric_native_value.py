# File: test_metric_native_value.py
# Description: Tests which Home Assistant state a synced Health metric produces.

"""Metric native value tests."""

from __future__ import annotations

from custom_components.apple_health_exporter_for_ha.metric_native_value import metric_native_value
from custom_components.apple_health_exporter_for_ha.sync_models import MetricSample


def test_metric_native_value_keeps_numeric_readings() -> None:
    """Ordinary Health metrics stay numeric."""
    sample = MetricSample(
        id="stepCount",
        name="Steps",
        value=1200.0,
        unit="steps",
        aggregation="sumToday",
        measured_at=None,
    )
    assert metric_native_value(sample) == 1200.0


def test_metric_native_value_labels_activity_move_mode() -> None:
    """Activity Move Mode is shown as a readable label."""
    sample = MetricSample(
        id="activityMoveMode",
        name="Activity Move Mode",
        value=1.0,
        unit="value",
        aggregation="characteristic",
        measured_at=None,
    )
    assert metric_native_value(sample) == "Active Energy"


def test_metric_native_value_labels_biological_sex() -> None:
    """Biological Sex is shown as a readable label."""
    sample = MetricSample(
        id="biologicalSex",
        name="Biological Sex",
        value=2.0,
        unit="value",
        aggregation="characteristic",
        measured_at=None,
    )
    assert metric_native_value(sample) == "Male"


def test_metric_native_value_labels_wheelchair_use() -> None:
    """Wheelchair Use is shown as a readable label."""
    sample = MetricSample(
        id="wheelchairUse",
        name="Wheelchair Use",
        value=1.0,
        unit="value",
        aggregation="characteristic",
        measured_at=None,
    )
    assert metric_native_value(sample) == "No"


def test_metric_native_value_formats_activity_rings() -> None:
    """Activity Rings use the progress string when ring attributes exist."""
    sample = MetricSample(
        id="activitySummary",
        name="Activity Rings",
        value=1.0,
        unit="count",
        aggregation="activitySummary",
        measured_at=None,
        attributes={
            "move": 500.0,
            "move_goal": 500.0,
            "move_unit": "kcal",
            "exercise": 30.0,
            "exercise_goal": 30.0,
            "stand": 8.0,
            "stand_goal": 12.0,
        },
    )
    assert metric_native_value(sample) == "500/500 kcal, 30/30 min, 8/12 h"
