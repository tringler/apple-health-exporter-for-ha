# File: test_activity_ring_sensors.py
# Description: Tests that Move, Exercise, and Stand rings appear as Home Assistant sensors.

"""Activity ring sensor integration tests."""

from __future__ import annotations

from typing import Any

from pytest_homeassistant.common import MockConfigEntry
from pytest_homeassistant.typing import ClientSessionGenerator

from custom_components.apple_health_exporter_for_ha.const import DOMAIN
from homeassistant.core import HomeAssistant
from homeassistant.helpers import entity_registry as er


async def test_activity_ring_sensors_show_achieved_progress(
    hass: HomeAssistant,
    hass_client: ClientSessionGenerator,
    mock_config_entry: MockConfigEntry,
    webhook_id: str,
    secret: str,
    sync_payload: dict[str, Any],
) -> None:
    """Each ring sensor shows today's achieved value, goal, and percent."""
    mock_config_entry.add_to_hass(hass)
    assert await hass.config_entries.async_setup(mock_config_entry.entry_id)
    await hass.async_block_till_done()

    registry = er.async_get(hass)
    for key in ("move_ring", "exercise_ring", "stand_ring"):
        entity_id = registry.async_get_entity_id(
            "sensor", DOMAIN, f"{mock_config_entry.entry_id}_{key}"
        )
        assert entity_id is not None
        before = hass.states.get(entity_id)
        assert before is not None
        assert before.state == "unknown"

    sync_payload["metrics"] = [
        {
            "id": "activitySummary",
            "name": "Activity Rings",
            "value": 0,
            "unit": "",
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

    expected = {
        "move_ring": ("240.0", "kcal", 500.0, 48.0),
        "exercise_ring": ("4.0", "min", 30.0, 13.33),
        "stand_ring": ("8.0", "h", 12.0, 66.67),
    }
    for key, (state_value, unit, goal, percent) in expected.items():
        entity_id = registry.async_get_entity_id(
            "sensor", DOMAIN, f"{mock_config_entry.entry_id}_{key}"
        )
        assert entity_id is not None
        state = hass.states.get(entity_id)
        assert state is not None
        assert state.state == state_value
        assert state.attributes["unit_of_measurement"] == unit
        assert state.attributes["goal"] == goal
        assert state.attributes["percent"] == percent
    assert await hass.config_entries.async_unload(mock_config_entry.entry_id)


async def test_move_ring_uses_minutes_in_move_time_mode(
    hass: HomeAssistant,
    hass_client: ClientSessionGenerator,
    mock_config_entry: MockConfigEntry,
    webhook_id: str,
    secret: str,
    sync_payload: dict[str, Any],
) -> None:
    """Move Time mode reports the Move ring in minutes."""
    mock_config_entry.add_to_hass(hass)
    assert await hass.config_entries.async_setup(mock_config_entry.entry_id)
    await hass.async_block_till_done()

    sync_payload["metrics"] = [
        {
            "id": "activitySummary",
            "name": "Activity Rings",
            "value": 1,
            "unit": "",
            "aggregation": "activitySummary",
            "attributes": {
                "move": 12.5,
                "move_goal": 30,
                "move_unit": "min",
                "exercise": 4,
                "exercise_goal": 30,
                "stand": 8,
                "stand_goal": 12,
                "closed_rings": 1,
            },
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
        "sensor", DOMAIN, f"{mock_config_entry.entry_id}_move_ring"
    )
    assert entity_id is not None
    state = hass.states.get(entity_id)
    assert state is not None
    assert state.state == "12.5"
    assert state.attributes["unit_of_measurement"] == "min"
    assert state.attributes["goal"] == 30.0
    assert await hass.config_entries.async_unload(mock_config_entry.entry_id)


async def test_stand_ring_uses_stand_hours_without_ring_attributes(
    hass: HomeAssistant,
    hass_client: ClientSessionGenerator,
    mock_config_entry: MockConfigEntry,
    webhook_id: str,
    secret: str,
    sync_payload: dict[str, Any],
) -> None:
    """Stand Ring shows Stand Hours when Activity Rings has no ring attributes."""
    mock_config_entry.add_to_hass(hass)
    assert await hass.config_entries.async_setup(mock_config_entry.entry_id)
    await hass.async_block_till_done()

    sync_payload["metrics"] = [
        {
            "id": "activitySummary",
            "name": "Activity Rings",
            "value": 0,
            "unit": "count",
            "aggregation": "activitySummary",
        },
        {
            "id": "appleStandHour",
            "name": "Stand Hours",
            "value": 9,
            "unit": "count",
            "aggregation": "categoryCountToday",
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

    entity_id = er.async_get(hass).async_get_entity_id(
        "sensor", DOMAIN, f"{mock_config_entry.entry_id}_stand_ring"
    )
    assert entity_id is not None
    state = hass.states.get(entity_id)
    assert state is not None
    assert state.state == "9.0"
    assert state.attributes["unit_of_measurement"] == "h"
    assert await hass.config_entries.async_unload(mock_config_entry.entry_id)
