"""Display names for Apple Health metric sensors."""

from __future__ import annotations

from .metric_display_name import metric_display_name


def metric_sensor_display_name(metric_id: str, sample_name: str | None) -> str:
    """Prefer the catalog name so a later sync cannot restore an ugly payload title."""
    catalog_name = metric_display_name(metric_id)
    if catalog_name != metric_id:
        return catalog_name
    if sample_name:
        return sample_name
    return metric_id
