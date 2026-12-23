# File: test_init_and_webhook.py
# Description: Setup, webhook ingest, sensors, calendar, diagnostics, and unload tests.

"""Integration runtime tests."""

from __future__ import annotations

from datetime import timedelta
from typing import Any
from unittest.mock import patch

from pytest_homeassistant.common import MockConfigEntry
from pytest_homeassistant.typing import ClientSessionGenerator

from custom_components.apple_health_exporter_for_ha.const import DOMAIN
from homeassistant.config_entries import ConfigEntryState
from homeassistant.core import HomeAssistant
from homeassistant.exceptions import ConfigEntryNotReady
from homeassistant.helpers import device_registry as dr
from homeassistant.helpers import entity_registry as er
from homeassistant.util import dt as dt_util


def _entity_state(hass: HomeAssistant, entry: MockConfigEntry, key: str) -> str:
    """Return the state of an entity by its unique id suffix."""
    entity_id = er.async_get(hass).async_get_entity_id("sensor", DOMAIN, f"{entry.entry_id}_{key}")
    assert entity_id is not None
    state = hass.states.get(entity_id)
    assert state is not None
    return state.state


async def _setup(hass: HomeAssistant, entry: MockConfigEntry) -> None:
    """Add and set up a config entry."""
    entry.add_to_hass(hass)
    assert await hass.config_entries.async_setup(entry.entry_id)
    await hass.async_block_till_done()


async def test_load_unload(hass: HomeAssistant, mock_config_entry: MockConfigEntry) -> None:
    """The integration loads and unloads cleanly."""
    await _setup(hass, mock_config_entry)
    assert mock_config_entry.state is ConfigEntryState.LOADED
    assert await hass.config_entries.async_unload(mock_config_entry.entry_id)
    assert mock_config_entry.state is ConfigEntryState.NOT_LOADED


async def test_setup_requires_webhook_id(hass: HomeAssistant) -> None:
    """Setup raises when the webhook id is missing."""
    entry = MockConfigEntry(domain=DOMAIN, data={})
    entry.add_to_hass(hass)
    assert not await hass.config_entries.async_setup(entry.entry_id)
    assert entry.state is ConfigEntryState.SETUP_RETRY


async def test_webhook_ping_and_sync(
    hass: HomeAssistant,
    hass_client: ClientSessionGenerator,
    mock_config_entry: MockConfigEntry,
    webhook_id: str,
    secret: str,
    sync_payload: dict[str, Any],
) -> None:
    """A valid ping and sync update sensors, calendar, and stored workouts."""
    await _setup(hass, mock_config_entry)
    client = await hass_client()

    ping = await client.post(
        f"/api/webhook/{webhook_id}",
        json={"schema_version": 1, "kind": "ping"},
        headers={"Authorization": f"Bearer {secret}"},
    )
    assert ping.status == 200
    assert await ping.text() == "ok"

    response = await client.post(
        f"/api/webhook/{webhook_id}",
        json=sync_payload,
        headers={"Authorization": f"Bearer {secret}"},
    )
    assert response.status == 200
    await hass.async_block_till_done()

    assert _entity_state(hass, mock_config_entry, "stepCount") == "1200.0"
    assert _entity_state(hass, mock_config_entry, "heartRate") == "72.0"
    assert _entity_state(hass, mock_config_entry, "workout_count") == "2"
    assert _entity_state(hass, mock_config_entry, "last_workout") == "Watch"
    calendar_id = er.async_get(hass).async_get_entity_id(
        "calendar", DOMAIN, f"{mock_config_entry.entry_id}_workouts"
    )
    assert calendar_id is not None

    second = await client.post(
        f"/api/webhook/{webhook_id}",
        json=sync_payload,
        headers={"X-Apple-Health-Secret": secret},
    )
    assert second.status == 200


async def test_partial_metric_sync_updates_one_sensor_and_keeps_the_others(
    hass: HomeAssistant,
    hass_client: ClientSessionGenerator,
    mock_config_entry: MockConfigEntry,
    webhook_id: str,
    secret: str,
    sync_payload: dict[str, Any],
) -> None:
    """A live metric push updates that sensor and leaves the other readings in place."""
    await _setup(hass, mock_config_entry)
    client = await hass_client()
    first = await client.post(
        f"/api/webhook/{webhook_id}",
        json=sync_payload,
        headers={"Authorization": f"Bearer {secret}"},
    )
    assert first.status == 200
    await hass.async_block_till_done()

    partial = dict(sync_payload)
    partial["synced_at"] = sync_payload["synced_at"]
    partial["metrics"] = [
        {
            "id": "stepCount",
            "name": "Steps",
            "value": 1800,
            "unit": "steps",
            "aggregation": "sumToday",
        }
    ]
    partial["workouts"] = []
    partial["history"] = []
    response = await client.post(
        f"/api/webhook/{webhook_id}",
        json=partial,
        headers={"Authorization": f"Bearer {secret}"},
    )
    assert response.status == 200
    await hass.async_block_till_done()

    assert _entity_state(hass, mock_config_entry, "stepCount") == "1800.0"
    assert _entity_state(hass, mock_config_entry, "heartRate") == "72.0"
    assert _entity_state(hass, mock_config_entry, "workout_count") == "2"
    assert await hass.config_entries.async_unload(mock_config_entry.entry_id)


async def test_webhook_auth_and_payload_errors(
    hass: HomeAssistant,
    hass_client: ClientSessionGenerator,
    mock_config_entry: MockConfigEntry,
    webhook_id: str,
    secret: str,
) -> None:
    """Bad secrets, unknown webhooks, and invalid payloads are rejected."""
    await _setup(hass, mock_config_entry)
    client = await hass_client()

    unauthorized = await client.post(
        f"/api/webhook/{webhook_id}",
        json={"schema_version": 1, "kind": "ping"},
        headers={"Authorization": "Bearer wrong"},
    )
    assert unauthorized.status == 401

    bad = await client.post(
        f"/api/webhook/{webhook_id}",
        json={"schema_version": 1, "kind": "nope"},
        headers={"Authorization": f"Bearer {secret}"},
    )
    assert bad.status == 400

    missing = await client.post(
        "/api/webhook/does-not-exist",
        json={"schema_version": 1, "kind": "ping"},
    )
    assert missing.status == 200
    assert await missing.text() == ""


async def test_duplicate_device_conflict(
    hass: HomeAssistant,
    hass_client: ClientSessionGenerator,
    webhook_id: str,
    secret: str,
    sync_payload: dict[str, Any],
) -> None:
    """The same iPhone cannot bind to two config entries."""
    first = MockConfigEntry(
        domain=DOMAIN,
        title="One",
        unique_id="one",
        data={"webhook_id": webhook_id, "secret": secret, "name": "One"},
    )
    second = MockConfigEntry(
        domain=DOMAIN,
        title="Two",
        unique_id="two",
        data={"webhook_id": "b" * 64, "secret": secret, "name": "Two"},
    )
    await _setup(hass, first)
    await _setup(hass, second)
    client = await hass_client()
    first_sync = await client.post(
        f"/api/webhook/{webhook_id}",
        json=sync_payload,
        headers={"Authorization": f"Bearer {secret}"},
    )
    assert first_sync.status == 200
    conflict = await client.post(
        f"/api/webhook/{'b' * 64}",
        json=sync_payload,
        headers={"Authorization": f"Bearer {secret}"},
    )
    assert conflict.status == 409


async def test_diagnostics_redact_secrets(
    hass: HomeAssistant, mock_config_entry: MockConfigEntry
) -> None:
    """Diagnostics omit the webhook secret."""
    await _setup(hass, mock_config_entry)
    from custom_components.apple_health_exporter_for_ha.diagnostics import (
        async_get_config_entry_diagnostics,
    )

    diagnostics = await async_get_config_entry_diagnostics(hass, mock_config_entry)
    assert diagnostics["entry"]["data"]["secret"] == "**REDACTED**"


async def test_stale_sync_marks_unavailable(
    hass: HomeAssistant,
    hass_client: ClientSessionGenerator,
    mock_config_entry: MockConfigEntry,
    webhook_id: str,
    secret: str,
    sync_payload: dict[str, Any],
) -> None:
    """Sensors become unavailable after the stale timeout."""
    mock_config_entry.add_to_hass(hass)
    hass.config_entries.async_update_entry(mock_config_entry, options={"stale_after_hours": 1})
    assert await hass.config_entries.async_setup(mock_config_entry.entry_id)
    client = await hass_client()
    sync_payload["synced_at"] = (dt_util.utcnow() - timedelta(hours=3)).isoformat()
    response = await client.post(
        f"/api/webhook/{webhook_id}",
        json=sync_payload,
        headers={"Authorization": f"Bearer {secret}"},
    )
    assert response.status == 200
    await hass.async_block_till_done()
    assert _entity_state(hass, mock_config_entry, "stepCount") == "unavailable"


async def test_remove_device_clears_data(
    hass: HomeAssistant,
    hass_client: ClientSessionGenerator,
    mock_config_entry: MockConfigEntry,
    webhook_id: str,
    secret: str,
    sync_payload: dict[str, Any],
) -> None:
    """Removing the device clears stored workouts."""
    await _setup(hass, mock_config_entry)
    client = await hass_client()
    await client.post(
        f"/api/webhook/{webhook_id}",
        json=sync_payload,
        headers={"Authorization": f"Bearer {secret}"},
    )
    await hass.async_block_till_done()
    device = dr.async_get(hass).async_get_device_by_identifier(
        (DOMAIN, mock_config_entry.entry_id), mock_config_entry.entry_id
    )
    assert device is not None
    from custom_components.apple_health_exporter_for_ha import async_remove_config_entry_device

    assert await async_remove_config_entry_device(hass, mock_config_entry, device)
    assert mock_config_entry.runtime_data.workouts == {}


async def test_calendar_events_and_recovery(
    hass: HomeAssistant,
    hass_client: ClientSessionGenerator,
    mock_config_entry: MockConfigEntry,
    webhook_id: str,
    secret: str,
    sync_payload: dict[str, Any],
) -> None:
    """Calendar returns stored workouts and a later sync restores availability."""
    mock_config_entry.add_to_hass(hass)
    hass.config_entries.async_update_entry(mock_config_entry, options={"stale_after_hours": 1})
    assert await hass.config_entries.async_setup(mock_config_entry.entry_id)
    client = await hass_client()
    stale_payload = dict(sync_payload)
    stale_payload["synced_at"] = (dt_util.utcnow() - timedelta(hours=3)).isoformat()
    await client.post(
        f"/api/webhook/{webhook_id}",
        json=stale_payload,
        headers={"Authorization": f"Bearer {secret}"},
    )
    await hass.async_block_till_done()
    sync_payload["synced_at"] = dt_util.utcnow().isoformat()
    sync_payload["metrics"][0]["measured_at"] = sync_payload["synced_at"]
    await client.post(
        f"/api/webhook/{webhook_id}",
        json=sync_payload,
        headers={"Authorization": f"Bearer {secret}"},
    )
    await hass.async_block_till_done()
    calendar_id = er.async_get(hass).async_get_entity_id(
        "calendar", DOMAIN, f"{mock_config_entry.entry_id}_workouts"
    )
    assert calendar_id is not None
    calendar = hass.data["calendar"].get_entity(calendar_id)
    events = await calendar.async_get_events(
        hass,
        dt_util.parse_datetime("2026-12-19T00:00:00+00:00"),
        dt_util.parse_datetime("2026-12-22T00:00:00+00:00"),
    )
    assert len(events) == 2
    await mock_config_entry.runtime_data._async_check_stale(dt_util.utcnow())
    assert _entity_state(hass, mock_config_entry, "stepCount") == "1200.0"


async def test_webhook_without_runtime(
    hass: HomeAssistant,
    mock_config_entry: MockConfigEntry,
    webhook_id: str,
) -> None:
    """A webhook returns 404 when the matching entry is not loaded."""
    from aiohttp.test_utils import make_mocked_request

    from custom_components.apple_health_exporter_for_ha.webhook_handler import async_handle_webhook

    mock_config_entry.add_to_hass(hass)
    request = make_mocked_request("POST", f"/api/webhook/{webhook_id}")
    response = await async_handle_webhook(hass, webhook_id, request)
    assert response.status == 404


async def test_webhook_returns_413_when_payload_too_large(
    hass: HomeAssistant,
    mock_config_entry: MockConfigEntry,
    webhook_id: str,
    secret: str,
) -> None:
    """An oversized webhook body returns 413 instead of an empty success."""
    from unittest.mock import AsyncMock

    from aiohttp.test_utils import make_mocked_request
    from aiohttp.web import HTTPRequestEntityTooLarge

    from custom_components.apple_health_exporter_for_ha.webhook_handler import async_handle_webhook

    await _setup(hass, mock_config_entry)
    request = make_mocked_request(
        "POST",
        f"/api/webhook/{webhook_id}",
        headers={"Authorization": f"Bearer {secret}"},
    )
    request.json = AsyncMock(side_effect=HTTPRequestEntityTooLarge(16, 17))
    response = await async_handle_webhook(hass, webhook_id, request)
    assert response.status == 413
    assert response.text == "payload too large"


async def test_webhook_returns_400_when_payload_cannot_be_read(
    hass: HomeAssistant,
    mock_config_entry: MockConfigEntry,
    webhook_id: str,
    secret: str,
) -> None:
    """A body that cannot be read returns 400 instead of an empty success."""
    from unittest.mock import AsyncMock

    from aiohttp.test_utils import make_mocked_request

    from custom_components.apple_health_exporter_for_ha.webhook_handler import async_handle_webhook

    await _setup(hass, mock_config_entry)
    request = make_mocked_request(
        "POST",
        f"/api/webhook/{webhook_id}",
        headers={"Authorization": f"Bearer {secret}"},
    )
    request.json = AsyncMock(side_effect=RuntimeError("broken body"))
    response = await async_handle_webhook(hass, webhook_id, request)
    assert response.status == 400
    assert response.text == "invalid payload"


async def test_webhook_returns_500_when_apply_fails(
    hass: HomeAssistant,
    hass_client: ClientSessionGenerator,
    mock_config_entry: MockConfigEntry,
    webhook_id: str,
    secret: str,
    sync_payload: dict[str, Any],
) -> None:
    """A handler failure returns 500 instead of an empty Home Assistant success."""
    await _setup(hass, mock_config_entry)
    client = await hass_client()
    with patch.object(
        mock_config_entry.runtime_data,
        "async_apply_payload",
        side_effect=RuntimeError("boom"),
    ):
        response = await client.post(
            f"/api/webhook/{webhook_id}",
            json=sync_payload,
            headers={"Authorization": f"Bearer {secret}"},
        )
    assert response.status == 500
    assert await response.text() == "sync failed"


async def test_chunked_history_keeps_running_sum(
    hass: HomeAssistant,
    hass_client: ClientSessionGenerator,
    mock_config_entry: MockConfigEntry,
    webhook_id: str,
    secret: str,
    sync_payload: dict[str, Any],
) -> None:
    """A second history chunk for the same sync continues the previous sum."""
    await _setup(hass, mock_config_entry)
    client = await hass_client()
    first = dict(sync_payload)
    first["history"] = [
        {
            "id": "stepCount",
            "unit": "steps",
            "aggregation": "sumToday",
            "points": [
                {"start": "2026-12-20T10:00:00+00:00", "sum": 400, "state": 400}
            ],
        }
    ]
    second = dict(sync_payload)
    second["history"] = [
        {
            "id": "stepCount",
            "unit": "steps",
            "aggregation": "sumToday",
            "points": [
                {"start": "2026-12-20T11:00:00+00:00", "sum": 150, "state": 150}
            ],
        }
    ]
    with patch(
        "custom_components.apple_health_exporter_for_ha.coordinator.import_metric_statistics",
        return_value=400.0,
    ) as mocked:
        first_response = await client.post(
            f"/api/webhook/{webhook_id}",
            json=first,
            headers={"Authorization": f"Bearer {secret}"},
        )
        assert first_response.status == 200
        await hass.async_block_till_done()
        second_response = await client.post(
            f"/api/webhook/{webhook_id}",
            json=second,
            headers={"Authorization": f"Bearer {secret}"},
        )
        assert second_response.status == 200
        await hass.async_block_till_done()
        assert mocked.call_args.kwargs["starting_sum"] == 400.0


async def test_restore_from_storage(
    hass: HomeAssistant,
    hass_client: ClientSessionGenerator,
    mock_config_entry: MockConfigEntry,
    webhook_id: str,
    secret: str,
    sync_payload: dict[str, Any],
) -> None:
    """A reload restores the last sync from storage."""
    await _setup(hass, mock_config_entry)
    client = await hass_client()
    await client.post(
        f"/api/webhook/{webhook_id}",
        json=sync_payload,
        headers={"Authorization": f"Bearer {secret}"},
    )
    await hass.async_block_till_done()
    assert await hass.config_entries.async_unload(mock_config_entry.entry_id)
    assert await hass.config_entries.async_setup(mock_config_entry.entry_id)
    await hass.async_block_till_done()
    assert _entity_state(hass, mock_config_entry, "workout_count") == "2"


async def test_optional_metric_sensor_starts_disabled(
    hass: HomeAssistant,
    hass_client: ClientSessionGenerator,
    mock_config_entry: MockConfigEntry,
    webhook_id: str,
    secret: str,
    sync_payload: dict[str, Any],
) -> None:
    """A metric outside the default set exists after setup and stays disabled."""
    await _setup(hass, mock_config_entry)
    registry = er.async_get(hass)
    entity_id = registry.async_get_entity_id(
        "sensor", DOMAIN, f"{mock_config_entry.entry_id}_headache"
    )
    assert entity_id is not None
    registry_entry = registry.async_get(entity_id)
    assert registry_entry is not None
    assert registry_entry.disabled_by is not None

    client = await hass_client()
    payload = dict(sync_payload)
    payload["metrics"] = [
        *sync_payload["metrics"],
        {
            "id": "headache",
            "name": "Headache",
            "value": 1,
            "unit": "value",
            "aggregation": "categoryLatest",
        },
    ]
    response = await client.post(
        f"/api/webhook/{webhook_id}",
        json=payload,
        headers={"Authorization": f"Bearer {secret}"},
    )
    assert response.status == 200
    await hass.async_block_till_done()

    registry_entry = registry.async_get(entity_id)
    assert registry_entry is not None
    assert registry_entry.disabled_by is not None
    assert hass.states.get(entity_id) is None
    assert _entity_state(hass, mock_config_entry, "stepCount") == "1200.0"


async def test_enable_sensors_with_data_option_enables_optional_metric(
    hass: HomeAssistant,
    hass_client: ClientSessionGenerator,
    mock_config_entry: MockConfigEntry,
    webhook_id: str,
    secret: str,
    sync_payload: dict[str, Any],
) -> None:
    """Turning on the option enables synced metric sensors that have data."""
    await _setup(hass, mock_config_entry)
    client = await hass_client()
    payload = dict(sync_payload)
    payload["metrics"] = [
        *sync_payload["metrics"],
        {
            "id": "headache",
            "name": "Headache",
            "value": 1,
            "unit": "value",
            "aggregation": "categoryLatest",
        },
    ]
    response = await client.post(
        f"/api/webhook/{webhook_id}",
        json=payload,
        headers={"Authorization": f"Bearer {secret}"},
    )
    assert response.status == 200
    await hass.async_block_till_done()

    registry = er.async_get(hass)
    entity_id = registry.async_get_entity_id(
        "sensor", DOMAIN, f"{mock_config_entry.entry_id}_headache"
    )
    assert entity_id is not None
    registry_entry = registry.async_get(entity_id)
    assert registry_entry is not None
    assert registry_entry.disabled_by is not None

    hass.config_entries.async_update_entry(
        mock_config_entry,
        options={"enable_sensors_with_data": True, "stale_after_hours": 36},
    )
    assert await hass.config_entries.async_reload(mock_config_entry.entry_id)
    await hass.async_block_till_done()

    registry_entry = registry.async_get(entity_id)
    assert registry_entry is not None
    assert registry_entry.disabled_by is None
    assert _entity_state(hass, mock_config_entry, "headache") == "Not Present"


async def test_optional_metric_starts_enabled_when_option_is_on(
    hass: HomeAssistant,
    hass_client: ClientSessionGenerator,
    mock_config_entry: MockConfigEntry,
    webhook_id: str,
    secret: str,
    sync_payload: dict[str, Any],
) -> None:
    """Optional sensors stay disabled until a sync arrives, even when the option is on."""
    mock_config_entry.add_to_hass(hass)
    hass.config_entries.async_update_entry(
        mock_config_entry,
        options={"enable_sensors_with_data": True},
    )
    assert await hass.config_entries.async_setup(mock_config_entry.entry_id)
    await hass.async_block_till_done()

    registry = er.async_get(hass)
    entity_id = registry.async_get_entity_id(
        "sensor", DOMAIN, f"{mock_config_entry.entry_id}_headache"
    )
    assert entity_id is not None
    registry_entry = registry.async_get(entity_id)
    assert registry_entry is not None
    assert registry_entry.disabled_by is not None

    client = await hass_client()
    payload = dict(sync_payload)
    payload["metrics"] = [
        *sync_payload["metrics"],
        {
            "id": "headache",
            "name": "Headache",
            "value": 1,
            "unit": "value",
            "aggregation": "categoryLatest",
        },
    ]
    response = await client.post(
        f"/api/webhook/{webhook_id}",
        json=payload,
        headers={"Authorization": f"Bearer {secret}"},
    )
    assert response.status == 200
    await hass.async_block_till_done()

    registry_entry = registry.async_get(entity_id)
    assert registry_entry is not None
    assert registry_entry.disabled_by is None
    assert _entity_state(hass, mock_config_entry, "headache") == "Not Present"


async def test_existing_optional_metric_sensor_is_disabled_once(
    hass: HomeAssistant,
    mock_config_entry: MockConfigEntry,
) -> None:
    """Already registered optional sensors are disabled on the first setup after the change."""
    mock_config_entry.add_to_hass(hass)
    registry = er.async_get(hass)
    registry.async_get_or_create(
        "sensor",
        DOMAIN,
        f"{mock_config_entry.entry_id}_headache",
        config_entry=mock_config_entry,
        suggested_object_id="headache",
    )
    assert await hass.config_entries.async_setup(mock_config_entry.entry_id)
    await hass.async_block_till_done()

    entity_id = registry.async_get_entity_id(
        "sensor", DOMAIN, f"{mock_config_entry.entry_id}_headache"
    )
    assert entity_id is not None
    registry_entry = registry.async_get(entity_id)
    assert registry_entry is not None
    assert registry_entry.disabled_by is not None
