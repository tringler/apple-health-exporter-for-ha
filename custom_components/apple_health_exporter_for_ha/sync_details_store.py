"""Persisted store for the last sync session's metric snapshots.

Keeps the most recent entries so the UI can show which metrics were transmitted
during the last sync and how their values changed.
"""

from __future__ import annotations

from datetime import datetime
from typing import Any

from homeassistant.core import HomeAssistant
from homeassistant.helpers.storage import Store
from homeassistant.util import dt as dt_util

from .sync_models import SyncedMetricSnapshot

# Maximum number of snapshots retained across sync sessions.
MAX_SNAPSHOTS = 100

STORE_VERSION = 1
STORE_KEY_PREFIX = "apple_health_exporter_for_ha_sync_details"


class SyncDetailsStore:
    """Stores SyncedMetricSnapshot entries and persists them via HA storage."""

    def __init__(self, hass: HomeAssistant, entry_id: str) -> None:
        """Initialize an empty snapshot store for one config entry."""
        self.hass = hass
        self._entry_id = entry_id
        self._snapshots: list[SyncedMetricSnapshot] = []
        self._store: Store[dict[str, Any]] = Store(
            hass, STORE_VERSION, f"{STORE_KEY_PREFIX}.{entry_id}"
        )

    @property
    def snapshots(self) -> tuple[SyncedMetricSnapshot, ...]:
        """Return the currently stored snapshots as an immutable tuple."""
        return tuple(self._snapshots)

    async def async_load(self) -> None:
        """Restore snapshots from Home Assistant storage."""
        stored = await self._store.async_load()
        if not stored:
            self._snapshots = []
            return
        self._snapshots = [_restore_snapshot(item) for item in stored.get("snapshots", [])]

    async def async_save(self) -> None:
        """Persist the current snapshot list."""
        await self._store.async_save(
            {"snapshots": [_serialize_snapshot(snapshot) for snapshot in self._snapshots]}
        )

    def record(self, new_snapshots: list[SyncedMetricSnapshot]) -> None:
        """Append newly captured sync snapshots and trim to MAX_SNAPSHOTS.

        Newest entries are placed at the front of the list so the most recent
        sync is always at index 0.
        """
        if not new_snapshots:
            return
        combined = list(new_snapshots) + self._snapshots
        self._snapshots = combined[:MAX_SNAPSHOTS]

    def clear(self) -> None:
        """Drop all stored snapshots."""
        self._snapshots = []


def _serialize_snapshot(snapshot: SyncedMetricSnapshot) -> dict[str, Any]:
    """Convert a snapshot into a JSON-serializable dict."""
    return {
        "id": snapshot.id,
        "name": snapshot.name,
        "previous_value": snapshot.previous_value,
        "value": snapshot.value,
        "unit": snapshot.unit,
        "timestamp": snapshot.timestamp.isoformat(),
        "kind": snapshot.kind,
    }


def _restore_snapshot(data: dict[str, Any]) -> SyncedMetricSnapshot:
    """Rebuild a snapshot from its persisted dict representation."""
    timestamp_raw = data.get("timestamp")
    if isinstance(timestamp_raw, str):
        parsed = dt_util.parse_datetime(timestamp_raw)
        timestamp = parsed if parsed is not None else dt_util.utcnow()
    else:
        timestamp = dt_util.utcnow()
    if timestamp.tzinfo is None:
        timestamp = timestamp.replace(tzinfo=dt_util.UTC)
    previous_value = data.get("previous_value")
    if previous_value is not None:
        previous_value = float(previous_value)
    return SyncedMetricSnapshot(
        id=str(data.get("id", "")),
        name=str(data.get("name", "")),
        previous_value=previous_value,
        value=float(data.get("value", 0.0)),
        unit=str(data.get("unit", "")),
        timestamp=timestamp,
        kind=str(data.get("kind", "metric")),
    )
