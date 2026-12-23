# File: test_serialize_metric.py
# Description: Tests JSON snapshots of stored Health metrics, including optional attributes.

"""Metric serialization tests."""

from __future__ import annotations

from custom_components.apple_health_exporter_for_ha.serialize_metric import serialize_metric
from custom_components.apple_health_exporter_for_ha.sync_models import MetricSample


def test_serialize_metric_omits_empty_attributes() -> None:
    """Ordinary metrics stay compact in storage."""
    serialized = serialize_metric(
        MetricSample(
            id="stepCount",
            name="Steps",
            value=1200.0,
            unit="steps",
            aggregation="sumToday",
            measured_at=None,
        )
    )
    assert "attributes" not in serialized
    assert serialized["value"] == 1200.0


def test_serialize_metric_keeps_ring_attributes() -> None:
    """Activity ring attributes survive a storage round trip."""
    serialized = serialize_metric(
        MetricSample(
            id="activitySummary",
            name="Activity Rings",
            value=0.0,
            unit="count",
            aggregation="activitySummary",
            measured_at=None,
            attributes={"move": 240.0, "move_unit": "kcal"},
        )
    )
    assert serialized["attributes"] == {"move": 240.0, "move_unit": "kcal"}
