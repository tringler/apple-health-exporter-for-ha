"""Catalog aggregations for selectable Apple Health metrics."""

from __future__ import annotations

from .selectable_metric_catalog import SELECTABLE_METRICS


def metric_catalog_aggregation(metric_id: str) -> str:
    """Return the catalog aggregation for a metric, or latest when unknown."""
    entry = SELECTABLE_METRICS.get(metric_id)
    if entry is None:
        return "latest"
    return entry[1]
