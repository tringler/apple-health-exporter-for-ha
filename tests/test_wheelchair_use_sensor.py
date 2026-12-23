# File: test_wheelchair_use_sensor.py
# Description: Tests that Wheelchair Use appears as a readable Home Assistant sensor.

"""Wheelchair Use sensor integration tests."""

from __future__ import annotations

from typing import Any

from pytest_homeassistant.common import MockConfigEntry
from pytest_homeassistant.typing import ClientSessionGenerator

from custom_components.apple_health_exporter_for_ha.const import CONF_ENABLE_SENSORS_WITH_DATA, DOMAIN
from homeassistant.core import HomeAssistant
from homeassistant.helpers import entity_registry as er


async def test_wheelchair_use_sensor_shows_readable_state(
    hass: HomeAssistant,
    hass_client: ClientSessionGenerator,
    mock_config_entry: MockConfigEntry,
    webhook_id: str,
    secret: str,
    sync_payload: dict[str, Any],
) -> None:
    """A stored HealthKit wheelchair use value is shown as Yes or No."""
    mock_config_entry.add_to_hass(hass)
    hass.config_entries.async_update_entry(
        mock_config_entry, options={CONF_ENABLE_SENSORS_WITH_DATA: True}
    )
    assert await hass.config_entries.async_setup(mock_config_entry.entry_id)
    await hass.async_block_till_done()

    sync_payload["metrics"] = [
        {
            "id": "wheelchairUse",
            "name": "Wheelchair Use",
            "value": 1,
            "unit": "value",
            "aggregation": "characteristic",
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

    entity_id = er.async_get(hass).async_get_entity_id(
        "sensor", DOMAIN, f"{mock_config_entry.entry_id}_wheelchairUse"
    )
    assert entity_id is not None
    state = hass.states.get(entity_id)
    assert state is not None
    assert state.state == "No"
    assert state.attributes.get("device_class") == "enum"
    assert await hass.config_entries.async_unload(mock_config_entry.entry_id)
