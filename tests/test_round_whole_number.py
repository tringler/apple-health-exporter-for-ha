# File: test_round_whole_number.py
# Description: Tests that count, rate, duration, and similar readings are rounded to whole numbers.

"""Whole-number rounding tests."""

from __future__ import annotations

from custom_components.apple_health_exporter_for_ha.parse_sync_payload import parse_sync_payload
from custom_components.apple_health_exporter_for_ha.round_health_reading import (
    round_health_reading,
)
from custom_components.apple_health_exporter_for_ha.round_whole_number import (
    round_whole_number,
)


def test_round_whole_number_drops_the_fraction() -> None:
    """Whole-number units lose their fractional part."""
    assert round_whole_number(114.4) == 114.0
    assert round_whole_number(72.5) == 72.0
    assert round_whole_number(41.0) == 41.0


def test_count_rate_and_duration_units_use_whole_numbers() -> None:
    """Counts, heart rates, minutes, and similar units become whole numbers."""
    assert round_health_reading(118.6, "mmHg") == 119.0
    assert round_health_reading(79.4, "mmHg") == 79.0
    assert round_health_reading(41.2, "years") == 41.0
    assert round_health_reading(72.4567, "bpm") == 72.0
    assert round_health_reading(4996.4, "steps") == 4996.0
    assert round_health_reading(14.4, "breaths/min") == 14.0
    assert round_health_reading(34.33, "ms") == 34.0
    assert round_health_reading(73.01, "dB") == 73.0
    assert round_health_reading(23.4, "W") == 23.0
    assert round_health_reading(316.16, "min") == 316.0
    assert round_health_reading(2.4, "score") == 2.0
    assert round_health_reading(5.6, "index") == 6.0
    assert round_health_reading(88.4, "rpm") == 88.0
    assert round_health_reading(250.6, "mL") == 251.0
    assert round_health_reading(98.6, "mg/dL") == 99.0
    assert round_health_reading(3.2, "events") == 3.0
    assert round_health_reading(28.4, "d") == 28.0


def test_distance_and_stand_hours_use_whole_numbers() -> None:
    """Walking distance and stand hours become whole numbers."""
    assert round_health_reading(2270.56, "m", "distanceWalkingRunning") == 2271.0
    assert round_health_reading(500.4, "m", "sixMinuteWalkTestDistance") == 500.0
    assert round_health_reading(9.4, "h", "appleStandHour") == 9.0


def test_measurement_units_keep_two_decimals() -> None:
    """Weight, sleep hours, depth, and rates keep two decimal places."""
    assert round_health_reading(79.554, "kg") == 79.55
    assert round_health_reading(5.266, "h") == 5.27
    assert round_health_reading(2.346, "m", "underwaterDepth") == 2.35
    assert round_health_reading(0.114, "events/h") == 0.11
    assert round_health_reading(24.654, "%") == 24.65
    assert round_health_reading(0.284, "m/s") == 0.28
    assert round_health_reading(170.04, "cm") == 170.04
    assert round_health_reading(27.534, "BMI") == 27.53
    assert round_health_reading(35.514, "ml/kg/min") == 35.51


def test_parse_rounds_whole_number_metrics_and_history(sync_payload: dict) -> None:
    """Parsed heart rate, distance, stand hours, and duration become whole numbers."""
    sync_payload["metrics"][1]["value"] = 72.4567
    sync_payload["metrics"].extend(
        [
            {
                "id": "bloodPressureSystolic",
                "name": "Blood Pressure Systolic",
                "value": 118.6,
                "unit": "mmHg",
                "aggregation": "latest",
            },
            {
                "id": "dateOfBirth",
                "name": "Age",
                "value": 41.2,
                "unit": "years",
                "aggregation": "characteristic",
            },
            {
                "id": "distanceWalkingRunning",
                "name": "Walking + Running Distance",
                "value": 2270.56,
                "unit": "m",
                "aggregation": "sumToday",
            },
            {
                "id": "appleStandHour",
                "name": "Stand Hours",
                "value": 9.4,
                "unit": "h",
                "aggregation": "categoryCountToday",
            },
            {
                "id": "sleep",
                "name": "Sleep",
                "value": 316.16,
                "unit": "min",
                "aggregation": "sleepLastNight",
            },
            {
                "id": "underwaterDepth",
                "name": "Underwater Depth",
                "value": 2.346,
                "unit": "m",
                "aggregation": "latest",
            },
        ]
    )
    sync_payload["workouts"][0]["duration_min"] = 8.126
    sync_payload["history"][0]["points"][0]["sum"] = 400.129
    sync_payload["history"][0]["points"][0]["state"] = 400.129
    sync_payload["history"].append(
        {
            "id": "bloodPressureSystolic",
            "unit": "mmHg",
            "aggregation": "latest",
            "points": [
                {
                    "start": "2026-12-20T10:00:00+00:00",
                    "mean": 121.4,
                    "state": 121.4,
                }
            ],
        }
    )
    sync_payload["history"].append(
        {
            "id": "distanceWalkingRunning",
            "unit": "m",
            "aggregation": "sumToday",
            "points": [
                {
                    "start": "2026-12-20T10:00:00+00:00",
                    "sum": 2270.56,
                    "state": 2270.56,
                }
            ],
        }
    )

    payload = parse_sync_payload(sync_payload)
    systolic = next(
        metric for metric in payload.metrics if metric.id == "bloodPressureSystolic"
    )
    age = next(metric for metric in payload.metrics if metric.id == "dateOfBirth")
    distance = next(
        metric for metric in payload.metrics if metric.id == "distanceWalkingRunning"
    )
    stand_hours = next(
        metric for metric in payload.metrics if metric.id == "appleStandHour"
    )
    sleep = next(metric for metric in payload.metrics if metric.id == "sleep")
    depth = next(metric for metric in payload.metrics if metric.id == "underwaterDepth")
    history = next(
        series for series in payload.history if series.id == "bloodPressureSystolic"
    )
    distance_history = next(
        series for series in payload.history if series.id == "distanceWalkingRunning"
    )

    assert payload.metrics[1].value == 72.0
    assert systolic.value == 119.0
    assert age.value == 41.0
    assert distance.value == 2271.0
    assert stand_hours.value == 9.0
    assert sleep.value == 316.0
    assert depth.value == 2.35
    assert payload.workouts[0].duration_min == 8.0
    assert payload.history[0].points[0].sum == 400.0
    assert payload.history[0].points[0].state == 400.0
    assert history.points[0].mean == 121.0
    assert history.points[0].state == 121.0
    assert distance_history.points[0].sum == 2271.0
    assert distance_history.points[0].state == 2271.0
