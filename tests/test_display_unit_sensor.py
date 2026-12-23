# File: test_display_unit_sensor.py
# Description: Tests that Home Assistant sensors replace generic count and value units.

"""Display unit sensor integration tests."""

from __future__ import annotations

from typing import Any

from pytest_homeassistant.common import MockConfigEntry
from pytest_homeassistant.typing import ClientSessionGenerator

from custom_components.apple_health_exporter_for_ha.const import CONF_ENABLE_SENSORS_WITH_DATA, DOMAIN
from homeassistant.core import HomeAssistant
from homeassistant.helpers import entity_registry as er


async def test_sensors_replace_count_and_value_units(
    hass: HomeAssistant,
    hass_client: ClientSessionGenerator,
    mock_config_entry: MockConfigEntry,
    webhook_id: str,
    secret: str,
    sync_payload: dict[str, Any],
) -> None:
    """Stored count and value payloads appear with the matching unit."""
    mock_config_entry.add_to_hass(hass)
    hass.config_entries.async_update_entry(
        mock_config_entry, options={CONF_ENABLE_SENSORS_WITH_DATA: True}
    )
    assert await hass.config_entries.async_setup(mock_config_entry.entry_id)
    await hass.async_block_till_done()

    sync_payload["metrics"] = [
        {
            "id": "appleStandHour",
            "name": "Stand Hours",
            "value": 9,
            "unit": "count",
            "aggregation": "categoryCountToday",
        },
        {
            "id": "audiogram",
            "name": "Audiograms",
            "value": 1,
            "unit": "count",
            "aggregation": "sampleCount",
        },
        {
            "id": "appleSleepingBreathingDisturbances",
            "name": "Apple Sleeping Breathing Disturbances",
            "value": 0.11,
            "unit": "count",
            "aggregation": "latest",
        },
        {
            "id": "wheelchairUse",
            "name": "Wheelchair Use",
            "value": 1,
            "unit": "value",
            "aggregation": "characteristic",
        },
        {
            "id": "swimmingStrokeCount",
            "name": "Swimming Strokes",
            "value": 420,
            "unit": "count",
            "aggregation": "sumToday",
        },
        {
            "id": "dateOfBirth",
            "name": "Age",
            "value": 41,
            "unit": "",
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

    expected = {
        "appleStandHour": ("9.0", "h"),
        "audiogram": ("1.0", "audiograms"),
        "appleSleepingBreathingDisturbances": ("0.11", "events/h"),
        "wheelchairUse": ("No", None),
        "swimmingStrokeCount": ("420.0", "strokes"),
        "dateOfBirth": ("41.0", "years"),
    }
    registry = er.async_get(hass)
    for metric_id, (state_value, unit) in expected.items():
        entity_id = registry.async_get_entity_id(
            "sensor", DOMAIN, f"{mock_config_entry.entry_id}_{metric_id}"
        )
        assert entity_id is not None
        state = hass.states.get(entity_id)
        assert state is not None
        assert state.state == state_value
        assert state.attributes.get("unit_of_measurement") == unit
    assert await hass.config_entries.async_unload(mock_config_entry.entry_id)
