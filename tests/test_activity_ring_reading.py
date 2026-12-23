# File: test_activity_ring_reading.py
# Description: Tests achieved value, goal, unit, and percent for one Activity ring.

"""Activity ring reading tests."""

from __future__ import annotations

from homeassistant.components.sensor import SensorDeviceClass

from custom_components.apple_health_exporter_for_ha.activity_ring_achieved import activity_ring_achieved
from custom_components.apple_health_exporter_for_ha.activity_ring_device_class import (
    activity_ring_device_class,
)
from custom_components.apple_health_exporter_for_ha.activity_ring_goal import activity_ring_goal
from custom_components.apple_health_exporter_for_ha.activity_ring_percent import activity_ring_percent
from custom_components.apple_health_exporter_for_ha.activity_ring_unit import activity_ring_unit
from custom_components.apple_health_exporter_for_ha.sync_models import MetricSample


def _rings(**attributes: float | str) -> MetricSample:
    """Return an Activity Rings sample with the given attributes."""
    return MetricSample(
        id="activitySummary",
        name="Activity Rings",
        value=0.0,
        unit="",
        aggregation="activitySummary",
        measured_at=None,
        attributes=dict(attributes),
    )


def test_ring_readings_return_achieved_goal_unit_and_percent() -> None:
    """Each ring exposes today's progress against its goal."""
    sample = _rings(
        move=240.0,
        move_goal=500.0,
        move_unit="kcal",
        exercise=4.0,
        exercise_goal=30.0,
        stand=8.0,
        stand_goal=12.0,
    )
    assert activity_ring_achieved(sample, "move") == 240.0
    assert activity_ring_goal(sample, "move") == 500.0
    assert activity_ring_unit(sample, "move") == "kcal"
    assert activity_ring_percent(sample, "move") == 48.0
    assert activity_ring_achieved(sample, "exercise") == 4.0
    assert activity_ring_goal(sample, "exercise") == 30.0
    assert activity_ring_unit(sample, "exercise") == "min"
    assert activity_ring_percent(sample, "exercise") == 13.33
    assert activity_ring_achieved(sample, "stand") == 8.0
    assert activity_ring_goal(sample, "stand") == 12.0
    assert activity_ring_unit(sample, "stand") == "h"
    assert activity_ring_percent(sample, "stand") == 66.67


def test_ring_readings_are_missing_without_attributes() -> None:
    """Older Activity Rings payloads without ring attributes stay empty."""
    sample = _rings()
    assert activity_ring_achieved(sample, "move") is None
    assert activity_ring_goal(sample, "exercise") is None
    assert activity_ring_percent(sample, "stand") is None
    assert activity_ring_unit(sample, "move") is None


def test_ring_percent_is_missing_when_goal_is_zero() -> None:
    """A zero goal cannot produce a percent."""
    sample = _rings(move=10.0, move_goal=0.0, move_unit="kcal")
    assert activity_ring_percent(sample, "move") is None


def test_unknown_ring_names_return_no_reading() -> None:
    """Unknown ring names do not invent a value, goal, unit, or percent."""
    sample = _rings(move=240.0, move_goal=500.0, move_unit="kcal")
    assert activity_ring_achieved(sample, "unknown") is None
    assert activity_ring_goal(sample, "unknown") is None
    assert activity_ring_unit(sample, "unknown") is None
    assert activity_ring_percent(sample, "unknown") is None
    assert activity_ring_achieved(None, "move") is None
    assert activity_ring_device_class(sample, "move") == SensorDeviceClass.ENERGY
    assert activity_ring_device_class(sample, "exercise") == SensorDeviceClass.DURATION
    assert activity_ring_device_class(None, "move") is None
