# File: test_activity_ring_percent_sensors.py
# Description: Tests that Move, Exercise, and Stand ring completion appear as percent sensors.

"""Activity ring percent sensor integration tests."""

from __future__ import annotations

from typing import Any

from pytest_homeassistant.common import MockConfigEntry
from pytest_homeassistant.typing import ClientSessionGenerator

from custom_components.apple_health_exporter_for_ha.const import DOMAIN
from homeassistant.core import HomeAssistant
from homeassistant.helpers import entity_registry as er


async def test_activity_ring_percent_sensors_show_completion(
    hass: HomeAssistant,
    hass_client: ClientSessionGenerator,
    mock_config_entry: MockConfigEntry,
    webhook_id: str,
    secret: str,
    sync_payload: dict[str, Any],
) -> None:
    """Each ring percent sensor shows how much of the goal is already filled."""
    mock_config_entry.add_to_hass(hass)
    assert await hass.config_entries.async_setup(mock_config_entry.entry_id)
    await hass.async_block_till_done()

    registry = er.async_get(hass)
    for key in ("move_ring_percent", "exercise_ring_percent", "stand_ring_percent"):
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
        "move_ring_percent": ("48.0", 240.0, 500.0),
        "exercise_ring_percent": ("13.33", 4.0, 30.0),
        "stand_ring_percent": ("66.67", 8.0, 12.0),
    }
    for key, (state_value, achieved, goal) in expected.items():
        entity_id = registry.async_get_entity_id(
            "sensor", DOMAIN, f"{mock_config_entry.entry_id}_{key}"
        )
        assert entity_id is not None
        state = hass.states.get(entity_id)
        assert state is not None
        assert state.state == state_value
        assert state.attributes["unit_of_measurement"] == "%"
        assert state.attributes["achieved"] == achieved
        assert state.attributes["goal"] == goal
    assert await hass.config_entries.async_unload(mock_config_entry.entry_id)


async def test_stand_ring_percent_stays_unknown_without_goal(
    hass: HomeAssistant,
    hass_client: ClientSessionGenerator,
    mock_config_entry: MockConfigEntry,
    webhook_id: str,
    secret: str,
    sync_payload: dict[str, Any],
) -> None:
    """Stand Ring Percent stays empty when Activity Rings has no stand goal."""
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
        "sensor", DOMAIN, f"{mock_config_entry.entry_id}_stand_ring_percent"
    )
    assert entity_id is not None
    state = hass.states.get(entity_id)
    assert state is not None
    assert state.state == "unknown"
    assert await hass.config_entries.async_unload(mock_config_entry.entry_id)
