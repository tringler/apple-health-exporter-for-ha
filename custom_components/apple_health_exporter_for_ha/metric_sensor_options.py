"""Enum options for labeled Apple Health metric sensors."""

from __future__ import annotations

from .metric_enum_options import metric_enum_options


def metric_sensor_options(metric_id: str) -> list[str] | None:
    """Return enum options for one metric, or None when the sensor is not an enum."""
    return metric_enum_options(metric_id)
