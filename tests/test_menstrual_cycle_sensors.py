# File: test_menstrual_cycle_sensors.py
# Description: Tests last cycle duration, last period start, and the cycle calendar.

"""Menstrual cycle sensor and calendar integration tests."""

from __future__ import annotations

from typing import Any

from pytest_homeassistant.common import MockConfigEntry
from pytest_homeassistant.typing import ClientSessionGenerator

from custom_components.apple_health_exporter_for_ha.const import CONF_ENABLE_SENSORS_WITH_DATA, DOMAIN
from homeassistant.core import HomeAssistant
from homeassistant.helpers import entity_registry as er
from homeassistant.util import dt as dt_util


async def test_menstrual_cycle_sync_creates_duration_start_and_calendar(
    hass: HomeAssistant,
    hass_client: ClientSessionGenerator,
    mock_config_entry: MockConfigEntry,
    webhook_id: str,
    secret: str,
    sync_payload: dict[str, Any],
) -> None:
    """Synced flow samples appear as cycle duration, last period start, and calendar events."""
    mock_config_entry.add_to_hass(hass)
    hass.config_entries.async_update_entry(
        mock_config_entry, options={CONF_ENABLE_SENSORS_WITH_DATA: True}
    )
    assert await hass.config_entries.async_setup(mock_config_entry.entry_id)
    await hass.async_block_till_done()

    sync_payload["metrics"] = [
        {
            "id": "menstrualFlow",
            "name": "Menstrual Flow",
            "value": 3,
            "unit": "value",
            "aggregation": "categoryLatest",
        }
    ]
    sync_payload["menstrual_flow"] = [
        {
            "uuid": "mf-1",
            "start": "2026-10-01T08:00:00+00:00",
            "end": "2026-10-01T08:00:00+00:00",
            "flow": "medium",
            "cycle_start": True,
        },
        {
            "uuid": "mf-2",
            "start": "2026-10-03T08:00:00+00:00",
            "end": "2026-10-03T08:00:00+00:00",
            "flow": "light",
            "cycle_start": False,
        },
        {
            "uuid": "mf-3",
            "start": "2026-10-29T08:00:00+00:00",
            "end": "2026-10-31T08:00:00+00:00",
            "flow": "heavy",
            "cycle_start": True,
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
        "sensor", DOMAIN, f"{mock_config_entry.entry_id}_menstrualFlow"
    )
    duration_id = registry.async_get_entity_id(
        "sensor", DOMAIN, f"{mock_config_entry.entry_id}_last_menstrual_cycle_duration"
    )
    start_id = registry.async_get_entity_id(
        "sensor", DOMAIN, f"{mock_config_entry.entry_id}_last_period_start"
    )
    calendar_id = registry.async_get_entity_id(
        "calendar", DOMAIN, f"{mock_config_entry.entry_id}_menstrual_cycle"
    )
    assert metric_id is None
    assert duration_id is not None
    assert start_id is not None
    assert calendar_id is not None
    assert registry.async_get(duration_id).disabled_by is not None
    assert registry.async_get(start_id).disabled_by is not None
    assert registry.async_get(calendar_id).disabled_by is not None

    registry.async_update_entity(duration_id, disabled_by=None)
    registry.async_update_entity(start_id, disabled_by=None)
    registry.async_update_entity(calendar_id, disabled_by=None)
    await hass.config_entries.async_reload(mock_config_entry.entry_id)
    await hass.async_block_till_done()

    duration = hass.states.get(duration_id)
    start = hass.states.get(start_id)
    assert duration is not None
    assert start is not None
    assert duration.state == "28.0"
    assert duration.attributes.get("unit_of_measurement") == "d"
    assert start.state == dt_util.parse_datetime("2026-10-29T08:00:00+00:00").isoformat()

    calendar = hass.data["calendar"].get_entity(calendar_id)
    events = await calendar.async_get_events(
        hass,
        dt_util.parse_datetime("2026-10-01T00:00:00+00:00"),
        dt_util.parse_datetime("2026-11-01T00:00:00+00:00"),
    )
    assert len(events) == 2
    assert events[0].summary == "Menstrual flow"
    assert "Flow: Medium" in (events[0].description or "")
    assert "Cycle length: 28 d" in (events[0].description or "")
    assert events[1].start == dt_util.parse_datetime("2026-10-29T08:00:00+00:00")
    assert await hass.config_entries.async_unload(mock_config_entry.entry_id)
