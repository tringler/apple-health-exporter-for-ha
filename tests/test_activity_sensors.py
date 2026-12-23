# File: test_activity_sensors.py
# Description: Tests that Activity Rings and Activity Move Mode appear as readable Home Assistant sensors.

"""Activity sensor integration tests."""

from __future__ import annotations

from typing import Any

from pytest_homeassistant.common import MockConfigEntry
from pytest_homeassistant.typing import ClientSessionGenerator

from custom_components.apple_health_exporter_for_ha.const import CONF_ENABLE_SENSORS_WITH_DATA, DOMAIN
from homeassistant.core import HomeAssistant
from homeassistant.helpers import entity_registry as er


async def test_activity_sensors_show_readable_states(
    hass: HomeAssistant,
    hass_client: ClientSessionGenerator,
    mock_config_entry: MockConfigEntry,
    webhook_id: str,
    secret: str,
    sync_payload: dict[str, Any],
) -> None:
    """A sync with ring attributes and move mode creates readable sensor states."""
    mock_config_entry.add_to_hass(hass)
    hass.config_entries.async_update_entry(
        mock_config_entry, options={CONF_ENABLE_SENSORS_WITH_DATA: True}
    )
    assert await hass.config_entries.async_setup(mock_config_entry.entry_id)
    await hass.async_block_till_done()

    sync_payload["metrics"] = [
        {
            "id": "activitySummary",
            "name": "Activity Rings",
            "value": 0,
            "unit": "count",
            "aggregation": "activitySummary",
            "attributes": {
                "move": 240,
                "move_goal": 500,
                "move_unit": "kcal",
                "exercise": 4,
                "exercise_goal": 30,
                "stand": 8,
                "stand_goal": 12,
                "closed_rings": 0,
            },
        },
        {
            "id": "activityMoveMode",
            "name": "Activity Move Mode",
            "value": 1,
            "unit": "mode",
            "aggregation": "characteristic",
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

    rings_id = er.async_get(hass).async_get_entity_id(
        "sensor", DOMAIN, f"{mock_config_entry.entry_id}_activitySummary"
    )
    move_mode_id = er.async_get(hass).async_get_entity_id(
        "sensor", DOMAIN, f"{mock_config_entry.entry_id}_activityMoveMode"
    )
    assert rings_id is not None
    assert move_mode_id is not None
    rings = hass.states.get(rings_id)
    move_mode = hass.states.get(move_mode_id)
    assert rings is not None
    assert move_mode is not None
    assert rings.state == "240/500 kcal, 4/30 min, 8/12 h"
    assert rings.attributes["move"] == 240
    assert rings.attributes["exercise_goal"] == 30
    assert move_mode.state == "Active Energy"
    assert await hass.config_entries.async_unload(mock_config_entry.entry_id)
