"""Display names for selectable Apple Health metrics."""

from __future__ import annotations

from .selectable_metric_catalog import SELECTABLE_METRICS


def metric_display_name(metric_id: str) -> str:
    """Return the catalog name for a metric, or the raw id when unknown."""
    entry = SELECTABLE_METRICS.get(metric_id)
    if entry is None:
        return metric_id
    return entry[0]
