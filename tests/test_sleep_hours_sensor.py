# File: test_sleep_hours_sensor.py
# Description: Tests that Home Assistant keeps Sleep in minutes and also exposes Sleep Hours.

"""Sleep Hours sensor integration tests."""

from __future__ import annotations

from typing import Any

from pytest_homeassistant.common import MockConfigEntry
from pytest_homeassistant.typing import ClientSessionGenerator

from custom_components.apple_health_exporter_for_ha.const import DOMAIN
from homeassistant.core import HomeAssistant
from homeassistant.helpers import entity_registry as er


async def test_sleep_hours_sensor_keeps_minutes_and_adds_hours(
    hass: HomeAssistant,
    hass_client: ClientSessionGenerator,
    mock_config_entry: MockConfigEntry,
    webhook_id: str,
    secret: str,
    sync_payload: dict[str, Any],
) -> None:
    """Sleep stays in minutes and Sleep Hours shows the same night in hours."""
    mock_config_entry.add_to_hass(hass)
    assert await hass.config_entries.async_setup(mock_config_entry.entry_id)
    await hass.async_block_till_done()

    hours_id = er.async_get(hass).async_get_entity_id(
        "sensor", DOMAIN, f"{mock_config_entry.entry_id}_sleep_hours"
    )
    assert hours_id is not None
    hours_before = hass.states.get(hours_id)
    assert hours_before is not None
    assert hours_before.state == "unknown"

    sync_payload["metrics"] = [
        {
            "id": "sleep",
            "name": "Sleep",
            "value": 316.16,
            "unit": "min",
            "aggregation": "sleepLastNight",
        }
    ]
    client = await hass_client()
    response = await client.post(
        f"/api/webhook/{webhook_id}",
        json=sync_payload,
        headers={"Authorization": f"Bearer {secret}"},
    )
    assert response.status == 200
    await hass.async_block_till_done()

    sleep_id = er.async_get(hass).async_get_entity_id(
        "sensor", DOMAIN, f"{mock_config_entry.entry_id}_sleep"
    )
    hours_id = er.async_get(hass).async_get_entity_id(
        "sensor", DOMAIN, f"{mock_config_entry.entry_id}_sleep_hours"
    )
    assert sleep_id is not None
    assert hours_id is not None
    sleep = hass.states.get(sleep_id)
    hours = hass.states.get(hours_id)
    assert sleep is not None
    assert hours is not None
    assert sleep.state == "316.16"
    assert sleep.attributes["unit_of_measurement"] == "min"
    assert sleep.attributes["hours"] == 5.27
    assert hours.state == "5.27"
    assert hours.attributes["unit_of_measurement"] == "h"
    assert hours.attributes["minutes"] == 316.16
    assert await hass.config_entries.async_unload(mock_config_entry.entry_id)
