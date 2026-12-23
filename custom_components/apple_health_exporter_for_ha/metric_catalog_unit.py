"""Catalog units for selectable Apple Health metrics."""

from __future__ import annotations

from .selectable_metric_catalog import SELECTABLE_METRICS


def metric_catalog_unit(metric_id: str) -> str:
    """Return the catalog unit for a metric, or an empty string when unknown."""
    entry = SELECTABLE_METRICS.get(metric_id)
    if entry is None:
        return ""
    return entry[2]
