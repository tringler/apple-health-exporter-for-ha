# File: test_whole_number_sensors.py
# Description: Tests that Home Assistant shows count, rate, and duration sensors as whole numbers.

"""Whole-number sensor integration tests."""

from __future__ import annotations

from typing import Any

from pytest_homeassistant.common import MockConfigEntry
from pytest_homeassistant.typing import ClientSessionGenerator

from custom_components.apple_health_exporter_for_ha.const import (
    CONF_ENABLE_SENSORS_WITH_DATA,
    DOMAIN,
)
from homeassistant.core import HomeAssistant
from homeassistant.helpers import entity_registry as er


async def test_blood_pressure_and_age_sensors_show_whole_numbers(
    hass: HomeAssistant,
    hass_client: ClientSessionGenerator,
    mock_config_entry: MockConfigEntry,
    webhook_id: str,
    secret: str,
    sync_payload: dict[str, Any],
) -> None:
    """Blood pressure and age appear without decimal places."""
    mock_config_entry.add_to_hass(hass)
    hass.config_entries.async_update_entry(
        mock_config_entry, options={CONF_ENABLE_SENSORS_WITH_DATA: True}
    )
    assert await hass.config_entries.async_setup(mock_config_entry.entry_id)
    await hass.async_block_till_done()

    sync_payload["metrics"] = [
        {
            "id": "bloodPressureSystolic",
            "name": "Blood Pressure Systolic",
            "value": 118.6,
            "unit": "mmHg",
            "aggregation": "latest",
        },
        {
            "id": "bloodPressureDiastolic",
            "name": "Blood Pressure Diastolic",
            "value": 79.4,
            "unit": "mmHg",
            "aggregation": "latest",
        },
        {
            "id": "dateOfBirth",
            "name": "Age",
            "value": 41.2,
            "unit": "years",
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

    registry = er.async_get(hass)
    systolic_id = registry.async_get_entity_id(
        "sensor", DOMAIN, f"{mock_config_entry.entry_id}_bloodPressureSystolic"
    )
    diastolic_id = registry.async_get_entity_id(
        "sensor", DOMAIN, f"{mock_config_entry.entry_id}_bloodPressureDiastolic"
    )
    age_id = registry.async_get_entity_id(
        "sensor", DOMAIN, f"{mock_config_entry.entry_id}_dateOfBirth"
    )
    assert systolic_id is not None
    assert diastolic_id is not None
    assert age_id is not None

    systolic = hass.states.get(systolic_id)
    diastolic = hass.states.get(diastolic_id)
    age = hass.states.get(age_id)
    assert systolic is not None
    assert diastolic is not None
    assert age is not None
    assert systolic.state == "119.0"
    assert diastolic.state == "79.0"
    assert age.state == "41.0"
    assert systolic.attributes["unit_of_measurement"] == "mmHg"
    assert age.attributes["unit_of_measurement"] == "years"
    assert await hass.config_entries.async_unload(mock_config_entry.entry_id)


async def test_count_rate_and_distance_sensors_show_whole_numbers(
    hass: HomeAssistant,
    hass_client: ClientSessionGenerator,
    mock_config_entry: MockConfigEntry,
    webhook_id: str,
    secret: str,
    sync_payload: dict[str, Any],
) -> None:
    """Heart rate, distance, HRV, audio, and sleep appear without extra decimals."""
    mock_config_entry.add_to_hass(hass)
    hass.config_entries.async_update_entry(
        mock_config_entry, options={CONF_ENABLE_SENSORS_WITH_DATA: True}
    )
    assert await hass.config_entries.async_setup(mock_config_entry.entry_id)
    await hass.async_block_till_done()

    sync_payload["metrics"] = [
        {
            "id": "heartRate",
            "name": "Heart Rate",
            "value": 72.4567,
            "unit": "bpm",
            "aggregation": "latest",
        },
        {
            "id": "distanceWalkingRunning",
            "name": "Walking + Running Distance",
            "value": 2270.56,
            "unit": "m",
            "aggregation": "sumToday",
        },
        {
            "id": "heartRateVariabilitySDNN",
            "name": "Heart Rate Variability",
            "value": 34.33,
            "unit": "ms",
            "aggregation": "latest",
        },
        {
            "id": "environmentalAudioExposure",
            "name": "Environmental Audio",
            "value": 73.01,
            "unit": "dB",
            "aggregation": "latest",
        },
        {
            "id": "sleep",
            "name": "Sleep",
            "value": 316.16,
            "unit": "min",
            "aggregation": "sleepLastNight",
        },
        {
            "id": "bodyMass",
            "name": "Weight",
            "value": 79.554,
            "unit": "kg",
            "aggregation": "latest",
        },
        {
            "id": "underwaterDepth",
            "name": "Underwater Depth",
            "value": 2.346,
            "unit": "m",
            "aggregation": "latest",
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
    expected = {
        "heartRate": ("72.0", "bpm"),
        "distanceWalkingRunning": ("2271.0", "m"),
        "heartRateVariabilitySDNN": ("34.0", "ms"),
        "environmentalAudioExposure": ("73.0", "dB"),
        "sleep": ("316.0", "min"),
        "bodyMass": ("79.55", "kg"),
        "underwaterDepth": ("2.35", "m"),
    }
    for metric_id, (state_value, unit) in expected.items():
        entity_id = registry.async_get_entity_id(
            "sensor", DOMAIN, f"{mock_config_entry.entry_id}_{metric_id}"
        )
        assert entity_id is not None
        state = hass.states.get(entity_id)
        assert state is not None
        assert state.state == state_value
        assert state.attributes["unit_of_measurement"] == unit
    hours_id = registry.async_get_entity_id(
        "sensor", DOMAIN, f"{mock_config_entry.entry_id}_sleep_hours"
    )
    assert hours_id is not None
    hours = hass.states.get(hours_id)
    assert hours is not None
    assert hours.state == "5.27"
    assert await hass.config_entries.async_unload(mock_config_entry.entry_id)
