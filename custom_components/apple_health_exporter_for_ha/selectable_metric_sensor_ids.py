"""Metric ids that get a generic Apple Health sensor."""

from __future__ import annotations

from .dedicated_metric_ids import DEDICATED_METRIC_IDS
from .selectable_metric_catalog import SELECTABLE_METRICS


def selectable_metric_sensor_ids() -> frozenset[str]:
    """Return catalog metric ids that should exist as sensors before a sync."""
    return frozenset(SELECTABLE_METRICS) - DEDICATED_METRIC_IDS
