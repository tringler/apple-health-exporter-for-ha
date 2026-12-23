# File: test_parse_metric_attributes.py
# Description: Tests parsing of optional metric attributes from the iPhone payload.

"""Metric attribute parser tests."""

from __future__ import annotations

import pytest

from custom_components.apple_health_exporter_for_ha.parse_sync_payload import PayloadError, parse_sync_payload


def _sync_with_metric(metric: dict) -> dict:
    """Return a minimal sync payload that contains one metric."""
    return {
        "schema_version": 1,
        "kind": "sync",
        "device": {"id": "iphone-1", "name": "Tom iPhone"},
        "synced_at": "2026-12-21T12:00:00+00:00",
        "metrics": [metric],
        "workouts": [],
        "history": [],
    }


def test_parse_metric_attributes_rounds_numbers() -> None:
    """Numeric ring attributes are rounded, and kilocalorie Move values become whole numbers."""
    payload = parse_sync_payload(
        _sync_with_metric(
            {
                "id": "activitySummary",
                "name": "Activity Rings",
                "value": 0,
                "unit": "count",
                "aggregation": "activitySummary",
                "attributes": {
                    "move": 239.81600000000006,
                    "move_goal": 500,
                    "move_unit": "kcal",
                    "exercise": 4.4,
                    "exercise_goal": 30,
                    "stand": 8.4,
                    "stand_goal": 12,
                },
            }
        )
    )
    assert payload.metrics[0].attributes["move"] == 240.0
    assert payload.metrics[0].attributes["move_unit"] == "kcal"
    assert payload.metrics[0].attributes["exercise"] == 4.0
    assert payload.metrics[0].attributes["stand"] == 8.0


def test_parse_metric_without_attributes_uses_empty_dict() -> None:
    """Metrics without attributes stay compatible with older app builds."""
    payload = parse_sync_payload(
        _sync_with_metric(
            {
                "id": "stepCount",
                "name": "Steps",
                "value": 1200,
                "unit": "steps",
                "aggregation": "sumToday",
            }
        )
    )
    assert payload.metrics[0].attributes == {}


def test_parse_metric_attributes_rejects_invalid_types() -> None:
    """Attribute objects must contain strings or numbers."""
    with pytest.raises(PayloadError):
        parse_sync_payload(
            _sync_with_metric(
                {
                    "id": "activitySummary",
                    "name": "Activity Rings",
                    "value": 0,
                    "aggregation": "activitySummary",
                    "attributes": ["bad"],
                }
            )
        )
    with pytest.raises(PayloadError):
        parse_sync_payload(
            _sync_with_metric(
                {
                    "id": "activitySummary",
                    "name": "Activity Rings",
                    "value": 0,
                    "aggregation": "activitySummary",
                    "attributes": {"move": True},
                }
            )
        )
    with pytest.raises(PayloadError):
        parse_sync_payload(
            _sync_with_metric(
                {
                    "id": "activitySummary",
                    "name": "Activity Rings",
                    "value": 0,
                    "aggregation": "activitySummary",
                    "attributes": {"": 1},
                }
            )
        )
