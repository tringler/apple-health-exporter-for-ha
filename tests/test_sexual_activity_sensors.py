# File: test_sexual_activity_sensors.py
# Description: Tests Last Sexual Activity, duration, and the calendar.

"""Sexual activity sensor and calendar integration tests."""

from __future__ import annotations

from typing import Any

from pytest_homeassistant.common import MockConfigEntry
from pytest_homeassistant.typing import ClientSessionGenerator

from custom_components.apple_health_exporter_for_ha.const import CONF_ENABLE_SENSORS_WITH_DATA, DOMAIN
from homeassistant.core import HomeAssistant
from homeassistant.helpers import entity_registry as er
from homeassistant.util import dt as dt_util


async def test_sexual_activity_sync_creates_last_duration_and_calendar(
    hass: HomeAssistant,
    hass_client: ClientSessionGenerator,
    mock_config_entry: MockConfigEntry,
    webhook_id: str,
    secret: str,
    sync_payload: dict[str, Any],
) -> None:
    """Synced samples appear as a last timestamp, duration, and calendar events."""
    mock_config_entry.add_to_hass(hass)
    hass.config_entries.async_update_entry(
        mock_config_entry, options={CONF_ENABLE_SENSORS_WITH_DATA: True}
    )
    assert await hass.config_entries.async_setup(mock_config_entry.entry_id)
    await hass.async_block_till_done()

    sync_payload["metrics"] = [
        {
            "id": "sexualActivity",
            "name": "Sexual Activity",
            "value": 0,
            "unit": "value",
            "aggregation": "categoryLatest",
        }
    ]
    sync_payload["sexual_activity"] = [
        {
            "uuid": "sa-1",
            "start": "2026-12-20T21:00:00+00:00",
            "end": "2026-12-20T21:00:00+00:00",
            "protection_used": True,
        },
        {
            "uuid": "sa-2",
            "start": "2026-12-22T22:15:00+00:00",
            "end": "2026-12-22T22:40:00+00:00",
        },
    ]
    client = await hass_client()
    response = await client.post(
        f"/api/webhook/{webhook_id}",
        json=sync_payload,
        headers={"Authorization": f"Bearer {secret}"},
    )
    assert response.status == 200
    await hass.async_block_till_done()

    registry = er.async_get(hass)
    metric_id = registry.async_get_entity_id(
        "sensor", DOMAIN, f"{mock_config_entry.entry_id}_sexualActivity"
    )
    last_id = registry.async_get_entity_id(
        "sensor", DOMAIN, f"{mock_config_entry.entry_id}_last_sexual_activity"
    )
    duration_id = registry.async_get_entity_id(
        "sensor", DOMAIN, f"{mock_config_entry.entry_id}_last_sexual_activity_duration"
    )
    calendar_id = registry.async_get_entity_id(
        "calendar", DOMAIN, f"{mock_config_entry.entry_id}_sexual_activity"
    )
    assert metric_id is None
    assert last_id is not None
    assert duration_id is not None
    assert calendar_id is not None
    assert registry.async_get(last_id).disabled_by is not None
    assert registry.async_get(duration_id).disabled_by is not None
    assert registry.async_get(calendar_id).disabled_by is not None
    assert hass.states.get(last_id) is None
    assert hass.states.get(duration_id) is None

    registry.async_update_entity(last_id, disabled_by=None)
    registry.async_update_entity(duration_id, disabled_by=None)
    registry.async_update_entity(calendar_id, disabled_by=None)
    await hass.config_entries.async_reload(mock_config_entry.entry_id)
    await hass.async_block_till_done()

    last = hass.states.get(last_id)
    duration = hass.states.get(duration_id)
    assert last is not None
    assert duration is not None
    assert last.state == dt_util.parse_datetime("2026-12-22T22:40:00+00:00").isoformat()
    assert last.attributes.get("device_class") == "timestamp"
    assert last.attributes.get("sample_uuid") == "sa-2"
    assert duration.state == "25.0"
    assert duration.attributes.get("unit_of_measurement") == "min"
    assert duration.attributes.get("device_class") == "duration"
    assert last.attributes.get("duration_min") == 25.0

    calendar = hass.data["calendar"].get_entity(calendar_id)
    events = await calendar.async_get_events(
        hass,
        dt_util.parse_datetime("2026-12-20T00:00:00+00:00"),
        dt_util.parse_datetime("2026-12-23T00:00:00+00:00"),
    )
    assert [event.uid for event in events] == ["sa-1", "sa-2"]
    assert await hass.config_entries.async_unload(mock_config_entry.entry_id)


async def test_sexual_activity_entities_stay_disabled_when_sensors_with_data_are_enabled(
    hass: HomeAssistant,
    mock_config_entry: MockConfigEntry,
) -> None:
    """Sexual activity sensors and the calendar stay optional."""
    mock_config_entry.add_to_hass(hass)
    hass.config_entries.async_update_entry(
        mock_config_entry, options={CONF_ENABLE_SENSORS_WITH_DATA: True}
    )
    assert await hass.config_entries.async_setup(mock_config_entry.entry_id)
    await hass.async_block_till_done()

    registry = er.async_get(hass)
    for domain, key in (
        ("sensor", "last_sexual_activity"),
        ("sensor", "last_sexual_activity_duration"),
        ("calendar", "sexual_activity"),
    ):
        entity_id = registry.async_get_entity_id(
            domain, DOMAIN, f"{mock_config_entry.entry_id}_{key}"
        )
        assert entity_id is not None
        registry_entry = registry.async_get(entity_id)
        assert registry_entry is not None
        assert registry_entry.disabled_by is not None
        assert hass.states.get(entity_id) is None
    assert await hass.config_entries.async_unload(mock_config_entry.entry_id)


async def test_existing_sexual_activity_entities_are_disabled_once(
    hass: HomeAssistant,
    mock_config_entry: MockConfigEntry,
) -> None:
    """Already enabled sexual activity entities are turned off once."""
    mock_config_entry.add_to_hass(hass)
    registry = er.async_get(hass)
    last = registry.async_get_or_create(
        "sensor",
        DOMAIN,
        f"{mock_config_entry.entry_id}_last_sexual_activity",
        config_entry=mock_config_entry,
        suggested_object_id="last_sexual_activity",
    )
    duration = registry.async_get_or_create(
        "sensor",
        DOMAIN,
        f"{mock_config_entry.entry_id}_last_sexual_activity_duration",
        config_entry=mock_config_entry,
        suggested_object_id="last_sexual_activity_duration",
    )
    calendar = registry.async_get_or_create(
        "calendar",
        DOMAIN,
        f"{mock_config_entry.entry_id}_sexual_activity",
        config_entry=mock_config_entry,
        suggested_object_id="sexual_activity",
    )
    assert await hass.config_entries.async_setup(mock_config_entry.entry_id)
    await hass.async_block_till_done()

    assert registry.async_get(last.entity_id).disabled_by is not None
    assert registry.async_get(duration.entity_id).disabled_by is not None
    assert registry.async_get(calendar.entity_id).disabled_by is not None

    registry.async_update_entity(last.entity_id, disabled_by=None)
    await hass.config_entries.async_reload(mock_config_entry.entry_id)
    await hass.async_block_till_done()
    assert registry.async_get(last.entity_id).disabled_by is None
    assert await hass.config_entries.async_unload(mock_config_entry.entry_id)


async def test_failed_optional_flag_still_disables_existing_sexual_activity_entities(
    hass: HomeAssistant,
    mock_config_entry: MockConfigEntry,
) -> None:
    """A leftover optional flag from a failed reset still turns the entities off."""
    mock_config_entry.add_to_hass(hass)
    hass.config_entries.async_update_entry(
        mock_config_entry,
        data={
            **mock_config_entry.data,
            "sexual_activity_optional_applied": True,
        },
    )
    registry = er.async_get(hass)
    last = registry.async_get_or_create(
        "sensor",
        DOMAIN,
        f"{mock_config_entry.entry_id}_last_sexual_activity",
        config_entry=mock_config_entry,
        suggested_object_id="last_sexual_activity",
    )
    duration = registry.async_get_or_create(
        "sensor",
        DOMAIN,
        f"{mock_config_entry.entry_id}_last_sexual_activity_duration",
        config_entry=mock_config_entry,
        suggested_object_id="last_sexual_activity_duration",
    )
    calendar = registry.async_get_or_create(
        "calendar",
        DOMAIN,
        f"{mock_config_entry.entry_id}_sexual_activity",
        config_entry=mock_config_entry,
        suggested_object_id="sexual_activity",
    )
    assert await hass.config_entries.async_setup(mock_config_entry.entry_id)
    await hass.async_block_till_done()

    assert registry.async_get(last.entity_id).disabled_by is not None
    assert registry.async_get(duration.entity_id).disabled_by is not None
    assert registry.async_get(calendar.entity_id).disabled_by is not None
    assert await hass.config_entries.async_unload(mock_config_entry.entry_id)


async def test_setup_removes_obsolete_sexual_activity_metric_sensor(
    hass: HomeAssistant,
    mock_config_entry: MockConfigEntry,
) -> None:
    """The old Yes/No Sexual Activity metric sensor is removed on setup."""
    mock_config_entry.add_to_hass(hass)
    registry = er.async_get(hass)
    registry.async_get_or_create(
        "sensor",
        DOMAIN,
        f"{mock_config_entry.entry_id}_sexualActivity",
        config_entry=mock_config_entry,
    )
    assert await hass.config_entries.async_setup(mock_config_entry.entry_id)
    await hass.async_block_till_done()

    assert (
        registry.async_get_entity_id(
            "sensor", DOMAIN, f"{mock_config_entry.entry_id}_sexualActivity"
        )
        is None
    )
    assert await hass.config_entries.async_unload(mock_config_entry.entry_id)
