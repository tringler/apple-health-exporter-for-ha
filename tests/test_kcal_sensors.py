# File: test_kcal_sensors.py
# Description: Tests that Home Assistant shows kilocalorie sensors as whole numbers.

"""Kilocalorie sensor integration tests."""

from __future__ import annotations

from typing import Any

from pytest_homeassistant.common import MockConfigEntry
from pytest_homeassistant.typing import ClientSessionGenerator

from custom_components.apple_health_exporter_for_ha.const import CONF_ENABLE_SENSORS_WITH_DATA, DOMAIN
from homeassistant.core import HomeAssistant
from homeassistant.helpers import entity_registry as er


async def test_kcal_sensors_show_whole_numbers(
    hass: HomeAssistant,
    hass_client: ClientSessionGenerator,
    mock_config_entry: MockConfigEntry,
    webhook_id: str,
    secret: str,
    sync_payload: dict[str, Any],
) -> None:
    """Active Energy, Move Ring, and last workout energy appear as whole kilocalories."""
    mock_config_entry.add_to_hass(hass)
    hass.config_entries.async_update_entry(
        mock_config_entry, options={CONF_ENABLE_SENSORS_WITH_DATA: True}
    )
    assert await hass.config_entries.async_setup(mock_config_entry.entry_id)
    await hass.async_block_till_done()

    sync_payload["metrics"] = [
        {
            "id": "activeEnergyBurned",
            "name": "Active Energy",
            "value": 239.816,
            "unit": "kcal",
            "aggregation": "sumToday",
        },
        {
            "id": "activitySummary",
            "name": "Activity Rings",
            "value": 0,
            "unit": "",
            "aggregation": "activitySummary",
            "attributes": {
                "move": 239.82,
                "move_goal": 500.4,
                "move_unit": "kcal",
                "exercise": 4,
                "exercise_goal": 30,
                "stand": 8,
                "stand_goal": 12,
                "closed_rings": 0,
            },
        },
    ]
    sync_payload["workouts"][1]["energy_kcal"] = 462.555
    client = await hass_client()
    response = await client.post(
        f"/api/webhook/{webhook_id}",
        json=sync_payload,
        headers={"Authorization": f"Bearer {secret}"},
    )
    assert response.status == 200
    await hass.async_block_till_done()

    registry = er.async_get(hass)
    energy_id = registry.async_get_entity_id(
        "sensor", DOMAIN, f"{mock_config_entry.entry_id}_activeEnergyBurned"
    )
    move_id = registry.async_get_entity_id(
        "sensor", DOMAIN, f"{mock_config_entry.entry_id}_move_ring"
    )
    workout_id = registry.async_get_entity_id(
        "sensor", DOMAIN, f"{mock_config_entry.entry_id}_last_workout_energy"
    )
    assert energy_id is not None
    assert move_id is not None
    assert workout_id is not None

    energy = hass.states.get(energy_id)
    move = hass.states.get(move_id)
    workout = hass.states.get(workout_id)
    assert energy is not None
    assert move is not None
    assert workout is not None
    assert energy.state == "240.0"
    assert energy.attributes["unit_of_measurement"] == "kcal"
    assert move.state == "240.0"
    assert move.attributes["goal"] == 500.0
    assert workout.state == "463.0"
    assert await hass.config_entries.async_unload(mock_config_entry.entry_id)
