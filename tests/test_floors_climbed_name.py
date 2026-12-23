# File: test_floors_climbed_name.py
# Description: Tests that the flightsClimbed sensor is shown as Floors Climbed.

"""Floors Climbed naming tests."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from pytest_homeassistant.common import MockConfigEntry
from pytest_homeassistant.typing import ClientSessionGenerator

from custom_components.apple_health_exporter_for_ha.const import DOMAIN
from homeassistant.core import HomeAssistant
from homeassistant.helpers import entity_registry as er

TRANSLATIONS = Path("custom_components/apple_health_exporter_for_ha/translations/en.json")


def test_floors_climbed_translation_uses_floors() -> None:
    """The Home Assistant sensor name uses Floors Climbed."""
    names = json.loads(TRANSLATIONS.read_text())["entity"]["sensor"]
    assert names["flights_climbed"]["name"] == "Floors Climbed"


async def test_floors_climbed_sensor_friendly_name(
    hass: HomeAssistant,
    hass_client: ClientSessionGenerator,
    mock_config_entry: MockConfigEntry,
    webhook_id: str,
    secret: str,
    sync_payload: dict[str, Any],
) -> None:
    """A synced flightsClimbed metric appears as Floors Climbed."""
    mock_config_entry.add_to_hass(hass)
    assert await hass.config_entries.async_setup(mock_config_entry.entry_id)
    await hass.async_block_till_done()

    sync_payload["metrics"] = [
        {
            "id": "flightsClimbed",
            "name": "Floors Climbed",
            "value": 5,
            "unit": "floors",
            "aggregation": "sumToday",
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
        "sensor", DOMAIN, f"{mock_config_entry.entry_id}_flightsClimbed"
    )
    assert entity_id is not None
    state = hass.states.get(entity_id)
    assert state is not None
    assert state.attributes["friendly_name"].endswith("Floors Climbed")
    assert state.attributes["unit_of_measurement"] == "floors"
    assert await hass.config_entries.async_unload(mock_config_entry.entry_id)
