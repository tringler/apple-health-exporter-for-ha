"""Check whether a metric currently has a synced Apple Health value."""

from __future__ import annotations

from .coordinator import AppleHealthConfigEntry


def metric_has_synced_data(entry: AppleHealthConfigEntry, metric_id: str) -> bool:
    """Return True when the coordinator already stores a value for this metric."""
    coordinator = getattr(entry, "runtime_data", None)
    if coordinator is None:
        return False
    return metric_id in coordinator.metrics
