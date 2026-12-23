# File: test_round_health_value.py
# Description: Tests that Health readings are rounded to two decimal places.

"""Health value rounding tests."""

from __future__ import annotations

from custom_components.apple_health_exporter_for_ha.parse_sync_payload import parse_sync_payload
from custom_components.apple_health_exporter_for_ha.round_health_value import round_health_value


def test_round_health_value_keeps_two_decimals() -> None:
    """Long Health floats become two decimal places."""
    assert round_health_value(2119.6860152706504) == 2119.69
    assert round_health_value(239.81600000000006) == 239.82
    assert round_health_value(316.16011729439106) == 316.16
    assert round_health_value(5.0) == 5.0
    assert round_health_value(8) == 8.0


def test_parse_rounds_metric_workout_and_history_values(sync_payload: dict) -> None:
    """Parsed sync values keep at most two decimal places."""
    sync_payload["metrics"][1]["value"] = 72.4567
    sync_payload["workouts"][0]["duration_min"] = 8.126
    sync_payload["workouts"][0]["energy_kcal"] = 462.555
    sync_payload["history"][0]["points"][0]["sum"] = 400.129
    sync_payload["history"][0]["points"][0]["state"] = 400.129

    payload = parse_sync_payload(sync_payload)

    assert payload.metrics[1].value == 72.46
    assert payload.workouts[0].duration_min == 8.13
    assert payload.workouts[0].energy_kcal == 462.56
    assert payload.history[0].points[0].sum == 400.13
    assert payload.history[0].points[0].state == 400.13
