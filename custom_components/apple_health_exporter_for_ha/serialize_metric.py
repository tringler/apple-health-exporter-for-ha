"""Serialize one stored Health metric."""

from __future__ import annotations

from typing import Any

from .sync_models import MetricSample


def serialize_metric(metric: MetricSample) -> dict[str, Any]:
    """Return a JSON-serializable metric snapshot."""
    serialized: dict[str, Any] = {
        "id": metric.id,
        "name": metric.name,
        "value": metric.value,
        "unit": metric.unit,
        "aggregation": metric.aggregation,
        "measured_at": None
        if metric.measured_at is None
        else metric.measured_at.isoformat(),
    }
    if metric.attributes:
        serialized["attributes"] = metric.attributes
    return serialized
