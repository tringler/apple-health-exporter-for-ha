# File: test_round_kcal_value.py
# Description: Tests that kilocalorie readings are rounded to whole numbers.

"""Kilocalorie rounding tests."""

from __future__ import annotations

from custom_components.apple_health_exporter_for_ha.parse_sync_payload import parse_sync_payload
from custom_components.apple_health_exporter_for_ha.round_kcal_value import round_kcal_value


def test_round_kcal_value_uses_whole_numbers() -> None:
    """Kilocalorie readings lose their fractional part."""
    assert round_kcal_value(239.81600000000006) == 240.0
    assert round_kcal_value(462.555) == 463.0
    assert round_kcal_value(5.0) == 5.0


def test_parse_rounds_kcal_metrics_workouts_and_history(sync_payload: dict) -> None:
    """Parsed kilocalorie values become whole numbers."""
    sync_payload["metrics"].append(
        {
            "id": "activeEnergyBurned",
            "name": "Active Energy",
            "value": 239.816,
            "unit": "kcal",
            "aggregation": "sumToday",
        }
    )
    sync_payload["metrics"].append(
        {
            "id": "activitySummary",
            "name": "Activity Rings",
            "value": 0,
            "unit": "",
            "aggregation": "activitySummary",
            "attributes": {
                "move": 239.82,
                "move_goal": 500.4,
                "move_unit": "kcal",
                "exercise": 4.4,
                "exercise_goal": 30,
                "stand": 8,
                "stand_goal": 12,
            },
        }
    )
    sync_payload["workouts"][0]["energy_kcal"] = 462.555
    sync_payload["history"].append(
        {
            "id": "activeEnergyBurned",
            "unit": "kcal",
            "aggregation": "sumToday",
            "points": [
                {
                    "start": "2026-12-20T10:00:00+00:00",
                    "sum": 40.6,
                    "state": 40.6,
                }
            ],
        }
    )

    payload = parse_sync_payload(sync_payload)
    energy = next(metric for metric in payload.metrics if metric.id == "activeEnergyBurned")
    rings = next(metric for metric in payload.metrics if metric.id == "activitySummary")
    history = next(series for series in payload.history if series.id == "activeEnergyBurned")

    assert energy.value == 240.0
    assert rings.attributes["move"] == 240.0
    assert rings.attributes["move_goal"] == 500.0
    assert rings.attributes["exercise"] == 4.0
    assert payload.workouts[0].energy_kcal == 463.0
    assert history.points[0].sum == 41.0
    assert history.points[0].state == 41.0
