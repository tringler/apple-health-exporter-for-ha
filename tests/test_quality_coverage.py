# File: test_quality_coverage.py
# Description: Covers remaining coordinator, calendar, webhook, and statistics branches.

"""Additional coverage tests for quality-scale completeness."""

from __future__ import annotations

from datetime import UTC, datetime, timedelta
from typing import Any
from unittest.mock import patch

from pytest_homeassistant.common import MockConfigEntry
from pytest_homeassistant.typing import ClientSessionGenerator

from custom_components.apple_health_exporter_for_ha.const import DOMAIN
from custom_components.apple_health_exporter_for_ha.last_statistic_sum_before import last_statistic_sum_before
from custom_components.apple_health_exporter_for_ha.pending_setup_store import (
    clear_pending_setup,
    mark_pending_ping,
)
from homeassistant.core import HomeAssistant
from homeassistant.helpers import entity_registry as er
from homeassistant.util import dt as dt_util


async def _setup(hass: HomeAssistant, entry: MockConfigEntry) -> None:
    """Add and set up a config entry."""
    entry.add_to_hass(hass)
    assert await hass.config_entries.async_setup(entry.entry_id)
    await hass.async_block_till_done()


async def test_calendar_prefers_upcoming_workout(
    hass: HomeAssistant,
    hass_client: ClientSessionGenerator,
    mock_config_entry: MockConfigEntry,
    webhook_id: str,
    secret: str,
    sync_payload: dict[str, Any],
) -> None:
    """The calendar reports a workout that has not ended yet."""
    await _setup(hass, mock_config_entry)
    now = dt_util.now()
    payload = dict(sync_payload)
    payload["workouts"] = [
        {
            "uuid": "future",
            "activity": "running",
            "source": "Watch",
            "start": (now - timedelta(minutes=5)).isoformat(),
            "end": (now + timedelta(minutes=25)).isoformat(),
            "duration_min": 30,
            "energy_kcal": 200,
        }
    ]
    client = await hass_client()
    response = await client.post(
        f"/api/webhook/{webhook_id}",
        json=payload,
        headers={"Authorization": f"Bearer {secret}"},
    )
    assert response.status == 200
    await hass.async_block_till_done()
    calendar_id = er.async_get(hass).async_get_entity_id(
        "calendar", DOMAIN, f"{mock_config_entry.entry_id}_workouts"
    )
    assert calendar_id is not None
    state = hass.states.get(calendar_id)
    assert state is not None
    assert state.state == "on"
    assert await hass.config_entries.async_unload(mock_config_entry.entry_id)


async def test_auth_failure_starts_reauth(
    hass: HomeAssistant,
    hass_client: ClientSessionGenerator,
    mock_config_entry: MockConfigEntry,
    webhook_id: str,
) -> None:
    """A rejected secret starts the reauthentication flow."""
    await _setup(hass, mock_config_entry)
    client = await hass_client()
    response = await client.post(
        f"/api/webhook/{webhook_id}",
        json={"schema_version": 1, "kind": "ping"},
        headers={"Authorization": "Bearer wrong"},
    )
    assert response.status == 401
    await hass.async_block_till_done()
    flows = hass.config_entries.flow.async_progress_by_handler(DOMAIN)
    assert any(flow["context"].get("source") == "reauth" for flow in flows)
    assert await hass.config_entries.async_unload(mock_config_entry.entry_id)


async def test_coordinator_listener_and_empty_payload(
    hass: HomeAssistant, mock_config_entry: MockConfigEntry
) -> None:
    """Unsubscribing twice is safe, and a sync without a device is ignored."""
    await _setup(hass, mock_config_entry)
    coordinator = mock_config_entry.runtime_data
    remove = coordinator.async_add_listener(lambda: None)
    remove()
    remove()
    remove_metric = coordinator.async_add_metric_listener(lambda _ids: None)
    remove_metric()
    remove_metric()
    from custom_components.apple_health_exporter_for_ha.sync_models import SyncPayload

    await coordinator.async_apply_payload(
        SyncPayload(kind="sync", device=None, synced_at=None)
    )
    coordinator.import_available_history()
    assert await hass.config_entries.async_unload(mock_config_entry.entry_id)


async def test_history_import_error_is_logged(
    hass: HomeAssistant,
    hass_client: ClientSessionGenerator,
    mock_config_entry: MockConfigEntry,
    webhook_id: str,
    secret: str,
    sync_payload: dict[str, Any],
) -> None:
    """A failed history import does not fail the sync."""
    await _setup(hass, mock_config_entry)
    client = await hass_client()
    with patch(
        "custom_components.apple_health_exporter_for_ha.coordinator.import_metric_statistics",
        side_effect=RuntimeError("recorder"),
    ):
        response = await client.post(
            f"/api/webhook/{webhook_id}",
            json=sync_payload,
            headers={"Authorization": f"Bearer {secret}"},
        )
    assert response.status == 200
    assert await hass.config_entries.async_unload(mock_config_entry.entry_id)


def test_last_statistic_sum_handles_naive_start(hass: HomeAssistant) -> None:
    """A naive start timestamp is treated as UTC."""
    hass.data["recorder_instance"] = object()
    with patch(
        "custom_components.apple_health_exporter_for_ha.last_statistic_sum_before.DATA_INSTANCE",
        "recorder_instance",
    ), patch(
        "custom_components.apple_health_exporter_for_ha.last_statistic_sum_before.statistics_during_period",
        return_value={},
    ):
        assert (
            last_statistic_sum_before(hass, "sensor.missing", datetime(2026, 12, 21, 10, 0, 0))
            == 0.0
        )


def test_last_statistic_sum_handles_recorder_error(hass: HomeAssistant) -> None:
    """A recorder failure returns zero instead of raising."""
    hass.data["recorder_instance"] = object()
    with patch(
        "custom_components.apple_health_exporter_for_ha.last_statistic_sum_before.DATA_INSTANCE",
        "recorder_instance",
    ), patch(
        "custom_components.apple_health_exporter_for_ha.last_statistic_sum_before.statistics_during_period",
        side_effect=RuntimeError("recorder"),
    ):
        assert (
            last_statistic_sum_before(
                hass, "sensor.missing", datetime(2026, 12, 21, 10, 0, 0, tzinfo=UTC)
            )
            == 0.0
        )


def test_pending_setup_helpers_ignore_unknown_webhook() -> None:
    """Unknown setup webhooks stay unchanged."""
    mark_pending_ping("missing", "iphone-1")
    clear_pending_setup("missing")
    from custom_components.apple_health_exporter_for_ha.pending_setup_store import pending_setup_webhook_ids

    assert pending_setup_webhook_ids() == ()


async def test_stale_check_notifies_listeners(
    hass: HomeAssistant, mock_config_entry: MockConfigEntry
) -> None:
    """The stale checker notifies entities when availability changes."""
    await _setup(hass, mock_config_entry)
    coordinator = mock_config_entry.runtime_data
    coordinator.last_sync = dt_util.utcnow() - timedelta(hours=48)
    notified = {"count": 0}

    def _mark() -> None:
        notified["count"] += 1

    coordinator.async_add_listener(_mark)
    await coordinator._async_check_stale(dt_util.utcnow())
    assert coordinator.available is False
    assert notified["count"] == 1
    assert await hass.config_entries.async_unload(mock_config_entry.entry_id)


async def test_history_skips_unknown_and_empty_series(
    hass: HomeAssistant,
    hass_client: ClientSessionGenerator,
    mock_config_entry: MockConfigEntry,
    webhook_id: str,
    secret: str,
    sync_payload: dict[str, Any],
) -> None:
    """History import skips series without a sensor and series without points."""
    await _setup(hass, mock_config_entry)
    client = await hass_client()
    response = await client.post(
        f"/api/webhook/{webhook_id}",
        json=sync_payload,
        headers={"Authorization": f"Bearer {secret}"},
    )
    assert response.status == 200
    await hass.async_block_till_done()
    coordinator = mock_config_entry.runtime_data
    from custom_components.apple_health_exporter_for_ha.sync_models import HistorySeries

    coordinator.history = (
        HistorySeries(id="missingMetric", unit="", aggregation="latest", points=()),
        HistorySeries(id="stepCount", unit="steps", aggregation="sumToday", points=()),
    )
    coordinator._history_running_sums = {}
    coordinator.import_available_history()
    await coordinator.async_shutdown()
    await coordinator.async_shutdown()
    assert await hass.config_entries.async_unload(mock_config_entry.entry_id)


async def test_unknown_metric_and_workout_without_energy(
    hass: HomeAssistant,
    hass_client: ClientSessionGenerator,
    mock_config_entry: MockConfigEntry,
    webhook_id: str,
    secret: str,
    sync_payload: dict[str, Any],
) -> None:
    """Unknown metrics use the generic translation, and workouts may omit energy."""
    await _setup(hass, mock_config_entry)
    payload = dict(sync_payload)
    payload["metrics"] = [
        {
            "id": "customMetric",
            "name": "Custom Metric",
            "value": 3,
            "unit": "count",
            "aggregation": "latest",
        }
    ]
    payload["workouts"] = [{**sync_payload["workouts"][0], "energy_kcal": None}]
    client = await hass_client()
    response = await client.post(
        f"/api/webhook/{webhook_id}",
        json=payload,
        headers={"Authorization": f"Bearer {secret}"},
    )
    assert response.status == 200
    await hass.async_block_till_done()
    entity_id = er.async_get(hass).async_get_entity_id(
        "sensor", DOMAIN, f"{mock_config_entry.entry_id}_customMetric"
    )
    assert entity_id is not None
    last_workout_id = er.async_get(hass).async_get_entity_id(
        "sensor", DOMAIN, f"{mock_config_entry.entry_id}_last_workout"
    )
    assert last_workout_id is not None
    state = hass.states.get(last_workout_id)
    assert state is not None
    assert "energy_kcal" not in state.attributes
    from custom_components.apple_health_exporter_for_ha.metric_catalog import LAST_WORKOUT
    from custom_components.apple_health_exporter_for_ha.sensor import AppleHealthStaticSensor

    unknown = AppleHealthStaticSensor(
        mock_config_entry.runtime_data, "unknown_static", LAST_WORKOUT
    )
    assert unknown.native_value is None
    assert await hass.config_entries.async_unload(mock_config_entry.entry_id)


async def test_unload_failure_keeps_runtime(
    hass: HomeAssistant, mock_config_entry: MockConfigEntry
) -> None:
    """A failed platform unload does not shut the coordinator down."""
    from custom_components.apple_health_exporter_for_ha import async_unload_entry

    await _setup(hass, mock_config_entry)
    with patch.object(hass.config_entries, "async_unload_platforms", return_value=False):
        assert not await async_unload_entry(hass, mock_config_entry)
    assert await hass.config_entries.async_unload(mock_config_entry.entry_id)


async def test_webhook_lookup_skips_other_entries(
    hass: HomeAssistant,
    hass_client: ClientSessionGenerator,
    mock_config_entry: MockConfigEntry,
    webhook_id: str,
    secret: str,
) -> None:
    """Webhook lookup ignores other Apple Health entries."""
    other = MockConfigEntry(
        domain=DOMAIN,
        title="Other",
        unique_id="other",
        data={"webhook_id": "b" * 64, "secret": secret, "name": "Other"},
    )
    other.add_to_hass(hass)
    await _setup(hass, mock_config_entry)
    client = await hass_client()
    response = await client.post(
        f"/api/webhook/{webhook_id}",
        json={"schema_version": 1, "kind": "ping"},
        headers={"Authorization": f"Bearer {secret}"},
    )
    assert response.status == 200
    assert await hass.config_entries.async_unload(mock_config_entry.entry_id)
