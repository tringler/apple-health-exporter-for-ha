# File: test_activity_ring_fallback.py
# Description: Tests that ring sensors use already synced Stand Hours, Exercise Time, and Move values.

"""Activity ring fallback tests."""

from __future__ import annotations

from homeassistant.components.sensor import SensorDeviceClass

from custom_components.apple_health_exporter_for_ha.activity_ring_fallback_metric_id import (
    activity_ring_fallback_metric_id,
)
from custom_components.apple_health_exporter_for_ha.activity_ring_metrics_achieved import (
    activity_ring_metrics_achieved,
)
from custom_components.apple_health_exporter_for_ha.activity_ring_metrics_device_class import (
    activity_ring_metrics_device_class,
)
from custom_components.apple_health_exporter_for_ha.activity_ring_metrics_unit import (
    activity_ring_metrics_unit,
)
from custom_components.apple_health_exporter_for_ha.sync_models import MetricSample


def _metric(metric_id: str, value: float, unit: str, aggregation: str) -> MetricSample:
    """Return one stored metric without ring attributes."""
    return MetricSample(
        id=metric_id,
        name=metric_id,
        value=value,
        unit=unit,
        aggregation=aggregation,
        measured_at=None,
    )


def test_stand_ring_uses_stand_hours_when_summary_has_no_attributes() -> None:
    """Stand Ring reads Stand Hours when Activity Rings has no ring details."""
    metrics = {
        "activitySummary": _metric("activitySummary", 0.0, "count", "activitySummary"),
        "appleStandHour": _metric("appleStandHour", 9.0, "count", "categoryCountToday"),
    }
    assert activity_ring_metrics_achieved(metrics, "stand") == 9.0
    assert activity_ring_metrics_unit(metrics, "stand") == "h"


def test_exercise_and_move_rings_use_existing_daily_totals() -> None:
    """Exercise Ring and Move Ring reuse the matching daily totals."""
    metrics = {
        "activitySummary": _metric("activitySummary", 0.0, "count", "activitySummary"),
        "appleExerciseTime": _metric("appleExerciseTime", 4.0, "min", "sumToday"),
        "activeEnergyBurned": _metric("activeEnergyBurned", 239.82, "kcal", "sumToday"),
        "activityMoveMode": _metric("activityMoveMode", 1.0, "", "characteristic"),
    }
    assert activity_ring_metrics_achieved(metrics, "exercise") == 4.0
    assert activity_ring_metrics_achieved(metrics, "move") == 239.82
    assert activity_ring_metrics_unit(metrics, "move") == "kcal"


def test_move_ring_uses_move_time_when_that_mode_is_active() -> None:
    """Move Time mode falls back to today's Move Time."""
    metrics = {
        "appleMoveTime": _metric("appleMoveTime", 12.5, "min", "sumToday"),
        "activityMoveMode": _metric("activityMoveMode", 2.0, "", "characteristic"),
    }
    assert activity_ring_metrics_achieved(metrics, "move") == 12.5
    assert activity_ring_metrics_unit(metrics, "move") == "min"


def test_ring_attributes_win_over_fallback_metrics() -> None:
    """Activity Rings attributes stay the source of truth when they exist."""
    summary = MetricSample(
        id="activitySummary",
        name="Activity Rings",
        value=0.0,
        unit="",
        aggregation="activitySummary",
        measured_at=None,
        attributes={"stand": 8.0, "stand_goal": 12.0},
    )
    metrics = {
        "activitySummary": summary,
        "appleStandHour": _metric("appleStandHour", 9.0, "h", "categoryCountToday"),
    }
    assert activity_ring_metrics_achieved(metrics, "stand") == 8.0


def test_missing_fallback_metrics_leave_the_ring_empty() -> None:
    """A ring stays empty when neither summary attributes nor a fallback metric exist."""
    metrics = {
        "activitySummary": _metric("activitySummary", 0.0, "count", "activitySummary"),
    }
    assert activity_ring_fallback_metric_id(metrics, "unknown") is None
    assert activity_ring_metrics_achieved(metrics, "stand") is None
    assert activity_ring_metrics_achieved(metrics, "unknown") is None
    assert activity_ring_metrics_unit(metrics, "move") is None
    assert activity_ring_metrics_unit(metrics, "unknown") is None
    assert activity_ring_metrics_device_class(metrics, "stand") == SensorDeviceClass.DURATION
    assert activity_ring_metrics_device_class(metrics, "move") is None
