# File: test_sync_details.py
# Description: Tests for the sync-details store and the last_sync_details sensor.

"""Sync-details store and sensor tests."""

from __future__ import annotations

from datetime import UTC, datetime
from typing import Any

import pytest
from pytest_homeassistant.common import MockConfigEntry
from pytest_homeassistant.typing import ClientSessionGenerator

from custom_components.apple_health_exporter_for_ha.const import DOMAIN
from custom_components.apple_health_exporter_for_ha.sync_details_store import (
    MAX_SNAPSHOTS,
    SyncDetailsStore,
)
from custom_components.apple_health_exporter_for_ha.sync_models import SyncedMetricSnapshot
from homeassistant.core import HomeAssistant
from homeassistant.helpers import entity_registry as er


def _make_snapshot(
    metric_id: str = "stepCount",
    value: float = 1000.0,
    timestamp: datetime | None = None,
    previous_value: float | None = None,
    kind: str = "metric",
) -> SyncedMetricSnapshot:
    """Build a SyncedMetricSnapshot with sensible defaults."""
    return SyncedMetricSnapshot(
        id=metric_id,
        name="Steps",
        previous_value=previous_value,
        value=value,
        unit="steps",
        timestamp=timestamp or datetime(2026, 12, 24, 10, 0, tzinfo=UTC),
        kind=kind,
    )


def test_snapshot_is_frozen() -> None:
    """SyncedMetricSnapshot is immutable."""
    snapshot = _make_snapshot()
    with pytest.raises(AttributeError):
        snapshot.value = 999  # type: ignore[misc]


def test_store_record_trims_to_max(hass: HomeAssistant) -> None:
    """The store keeps at most MAX_SNAPSHOTS entries, newest first."""
    store = SyncDetailsStore(hass, "test-entry")
    first_ts = datetime(2026, 1, 1, tzinfo=UTC)
    old_batch = [
        _make_snapshot(metric_id=f"m{i}", value=float(i), timestamp=first_ts)
        for i in range(MAX_SNAPSHOTS)
    ]
    store.record(old_batch)
    assert len(store.snapshots) == MAX_SNAPSHOTS

    new_ts = datetime(2026, 12, 24, tzinfo=UTC)
    fresh = [_make_snapshot(metric_id="fresh", value=42.0, timestamp=new_ts)]
    store.record(fresh)

    assert len(store.snapshots) == MAX_SNAPSHOTS
    # Newest entry is at the front.
    assert store.snapshots[0].id == "fresh"
    # The very oldest entry (m99, at the end of the original batch) was trimmed
    # because we keep only MAX_SNAPSHOTS from the newest-first combined list.
    ids = [snapshot.id for snapshot in store.snapshots]
    assert "m99" not in ids
    assert "m0" in ids


def test_store_clear(hass: HomeAssistant) -> None:
    """clear() drops every snapshot."""
    store = SyncDetailsStore(hass, "test-entry-clear")
    store.record([_make_snapshot()])
    assert len(store.snapshots) == 1
    store.clear()
    assert store.snapshots == ()


async def test_store_persists_and_restores(hass: HomeAssistant) -> None:
    """Snapshots survive a save/load round-trip."""
    store = SyncDetailsStore(hass, "entry-persist")
    timestamp = datetime(2026, 6, 15, 12, 30, tzinfo=UTC)
    store.record(
        [
            SyncedMetricSnapshot(
                id="stepCount",
                name="Steps",
                previous_value=500.0,
                value=1200.0,
                unit="steps",
                timestamp=timestamp,
                kind="metric",
            )
        ]
    )
    await store.async_save()

    restored = SyncDetailsStore(hass, "entry-persist")
    await restored.async_load()
    assert len(restored.snapshots) == 1
    loaded = restored.snapshots[0]
    assert loaded.id == "stepCount"
    assert loaded.previous_value == 500.0
    assert loaded.value == 1200.0
    assert loaded.timestamp == timestamp
    assert loaded.kind == "metric"


async def test_sync_details_sensor_after_webhook(
    hass: HomeAssistant,
    hass_client: ClientSessionGenerator,
    mock_config_entry: MockConfigEntry,
    webhook_id: str,
    secret: str,
    sync_payload: dict[str, Any],
) -> None:
    """The last_sync_details sensor reports the synced metrics after a webhook sync."""
    mock_config_entry.add_to_hass(hass)
    assert await hass.config_entries.async_setup(mock_config_entry.entry_id)
    await hass.async_block_till_done()

    client = await hass_client()
    response = await client.post(
        f"/api/webhook/{webhook_id}",
        json=sync_payload,
        headers={"Authorization": f"Bearer {secret}"},
    )
    assert response.status == 200
    await hass.async_block_till_done()

    registry = er.async_get(hass)
    entity_id = registry.async_get_entity_id(
        "sensor", DOMAIN, f"{mock_config_entry.entry_id}_last_sync_details"
    )
    assert entity_id is not None
    state = hass.states.get(entity_id)
    assert state is not None
    # The fixture sends 2 metrics and 2 workouts = 4 synced items.
    assert int(state.state) == 4

    attrs = state.attributes
    assert "synced_metrics" in attrs
    assert len(attrs["synced_metrics"]) == 4
    assert attrs["metric_count"] == 2
    assert attrs["workout_count"] == 2
    names = {entry["name"] for entry in attrs["synced_metrics"]}
    assert "Steps" in names
    assert "Heart Rate" in names
    assert "traditional_strength_training" in names
    assert "running" in names
    # Each entry carries the expected keys.
    for entry in attrs["synced_metrics"]:
        assert "id" in entry
        assert "value" in entry
        assert "unit" in entry
        assert "timestamp" in entry
        assert "kind" in entry


async def test_last_sync_sensor_has_synced_metrics_attribute(
    hass: HomeAssistant,
    hass_client: ClientSessionGenerator,
    mock_config_entry: MockConfigEntry,
    webhook_id: str,
    secret: str,
    sync_payload: dict[str, Any],
) -> None:
    """The existing last_sync sensor exposes synced_metrics as an attribute."""
    mock_config_entry.add_to_hass(hass)
    assert await hass.config_entries.async_setup(mock_config_entry.entry_id)
    await hass.async_block_till_done()

    client = await hass_client()
    response = await client.post(
        f"/api/webhook/{webhook_id}",
        json=sync_payload,
        headers={"Authorization": f"Bearer {secret}"},
    )
    assert response.status == 200
    await hass.async_block_till_done()

    registry = er.async_get(hass)
    entity_id = registry.async_get_entity_id(
        "sensor", DOMAIN, f"{mock_config_entry.entry_id}_last_sync"
    )
    assert entity_id is not None
    state = hass.states.get(entity_id)
    assert state is not None

    attrs = state.attributes
    assert "synced_metrics" in attrs
    # The fixture sends 2 metrics and 2 workouts = 4 synced items.
    assert attrs["synced_metric_count"] == 4


async def test_sync_details_empty_before_first_sync(
    hass: HomeAssistant,
    mock_config_entry: MockConfigEntry,
) -> None:
    """The sensor reports 0 metrics before any sync."""
    mock_config_entry.add_to_hass(hass)
    assert await hass.config_entries.async_setup(mock_config_entry.entry_id)
    await hass.async_block_till_done()

    registry = er.async_get(hass)
    entity_id = registry.async_get_entity_id(
        "sensor", DOMAIN, f"{mock_config_entry.entry_id}_last_sync_details"
    )
    assert entity_id is not None
    state = hass.states.get(entity_id)
    assert state is not None
    assert int(state.state) == 0
    assert state.attributes["synced_metrics"] == []


async def test_sync_details_include_workouts(
    hass: HomeAssistant,
    hass_client: ClientSessionGenerator,
    mock_config_entry: MockConfigEntry,
    webhook_id: str,
    secret: str,
    sync_payload: dict[str, Any],
) -> None:
    """Workouts from the sync payload appear as snapshots with kind=workout."""
    mock_config_entry.add_to_hass(hass)
    assert await hass.config_entries.async_setup(mock_config_entry.entry_id)
    await hass.async_block_till_done()

    client = await hass_client()
    response = await client.post(
        f"/api/webhook/{webhook_id}",
        json=sync_payload,
        headers={"Authorization": f"Bearer {secret}"},
    )
    assert response.status == 200
    await hass.async_block_till_done()

    registry = er.async_get(hass)
    entity_id = registry.async_get_entity_id(
        "sensor", DOMAIN, f"{mock_config_entry.entry_id}_last_sync_details"
    )
    state = hass.states.get(entity_id)
    assert state is not None

    kinds = {entry["kind"] for entry in state.attributes["synced_metrics"]}
    assert "workout" in kinds
    assert "metric" in kinds
    workouts = [
        entry for entry in state.attributes["synced_metrics"] if entry["kind"] == "workout"
    ]
    # The fixture sends two workouts.
    assert len(workouts) == 2
    # Each workout carries the activity name.
    activities = {entry["name"] for entry in workouts}
    assert "traditional_strength_training" in activities
    assert "running" in activities


async def test_sync_details_previous_value_populated_on_second_sync(
    hass: HomeAssistant,
    hass_client: ClientSessionGenerator,
    mock_config_entry: MockConfigEntry,
    webhook_id: str,
    secret: str,
    sync_payload: dict[str, Any],
) -> None:
    """A second sync carries previous_value for metrics already stored."""
    mock_config_entry.add_to_hass(hass)
    assert await hass.config_entries.async_setup(mock_config_entry.entry_id)
    await hass.async_block_till_done()

    client = await hass_client()

    # First sync: steps = 1200, no previous value.
    first = await client.post(
        f"/api/webhook/{webhook_id}",
        json=sync_payload,
        headers={"Authorization": f"Bearer {secret}"},
    )
    assert first.status == 200
    await hass.async_block_till_done()

    # Second sync: bump the step count.
    updated = dict(sync_payload)
    updated["synced_at"] = datetime(2099, 1, 1, tzinfo=UTC).isoformat()
    updated_metrics = []
    for metric in sync_payload["metrics"]:
        entry = dict(metric)
        if entry["id"] == "stepCount":
            entry["value"] = 5000
        updated_metrics.append(entry)
    updated["metrics"] = updated_metrics

    second = await client.post(
        f"/api/webhook/{webhook_id}",
        json=updated,
        headers={"Authorization": f"Bearer {secret}"},
    )
    assert second.status == 200
    await hass.async_block_till_done()

    registry = er.async_get(hass)
    entity_id = registry.async_get_entity_id(
        "sensor", DOMAIN, f"{mock_config_entry.entry_id}_last_sync_details"
    )
    state = hass.states.get(entity_id)
    assert state is not None

    step_entry = next(
        entry
        for entry in state.attributes["synced_metrics"]
        if entry["id"] == "stepCount"
    )
    assert step_entry["value"] == 5000
    assert step_entry["previous_value"] == 1200
