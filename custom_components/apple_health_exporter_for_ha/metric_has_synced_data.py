"""Check whether a metric currently has a synced Apple Health value."""

from __future__ import annotations

from .coordinator import AppleHealthConfigEntry

SLEEP_SUMMARY_ENTITY_KEYS: frozenset[str] = frozenset(
    {
        "sleep_core_minutes",
        "sleep_deep_minutes",
        "sleep_rem_minutes",
        "sleep_awake_minutes",
        "sleep_score",
        "sleep_calendar",
    }
)


def metric_has_synced_data(entry: AppleHealthConfigEntry, metric_id: str) -> bool:
    """Return True when the coordinator already stores a value for this metric."""
    coordinator = getattr(entry, "runtime_data", None)
    if coordinator is None:
        return False
    if metric_id in SLEEP_SUMMARY_ENTITY_KEYS:
        return coordinator.sleep is not None
    return metric_id in coordinator.metrics
