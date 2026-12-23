# File: test_precreated_catalog_sensors.py
# Description: Tests that every selectable Health metric sensor exists before a sync.

"""Pre-created catalog sensor tests."""

from __future__ import annotations

from typing import Any

from pytest_homeassistant.common import MockConfigEntry
from pytest_homeassistant.typing import ClientSessionGenerator

from custom_components.apple_health_exporter_for_ha.const import (
    CONF_ENABLE_SENSORS_WITH_DATA,
    DOMAIN,
)
from custom_components.apple_health_exporter_for_ha.selectable_metric_sensor_ids import (
    selectable_metric_sensor_ids,
)
from homeassistant.core import HomeAssistant
from homeassistant.helpers import entity_registry as er


async def _setup(hass: HomeAssistant, entry: MockConfigEntry) -> None:
    """Add and set up a config entry."""
    entry.add_to_hass(hass)
    assert await hass.config_entries.async_setup(entry.entry_id)
    await hass.async_block_till_done()


def _registry_entry(hass: HomeAssistant, entry: MockConfigEntry, key: str):
    """Return the registry entry for one unique id suffix."""
    registry = er.async_get(hass)
    entity_id = registry.async_get_entity_id("sensor", DOMAIN, f"{entry.entry_id}_{key}")
    assert entity_id is not None
    registry_entry = registry.async_get(entity_id)
    assert registry_entry is not None
    return registry_entry


async def test_setup_creates_catalog_sensors_without_a_sync(
    hass: HomeAssistant,
    mock_config_entry: MockConfigEntry,
) -> None:
    """Every selectable metric sensor exists after setup, even with no Health data."""
    await _setup(hass, mock_config_entry)

    for metric_id in selectable_metric_sensor_ids():
        _registry_entry(hass, mock_config_entry, metric_id)

    default_sensor = _registry_entry(hass, mock_config_entry, "stepCount")
    optional_sensor = _registry_entry(hass, mock_config_entry, "headache")
    assert default_sensor.disabled_by is None
    assert optional_sensor.disabled_by is not None
    assert optional_sensor.original_device_class == "enum"
    rmssd = _registry_entry(hass, mock_config_entry, "heartRateVariabilityRMSSD")
    assert rmssd.original_name == "Heart Rate Variability RMSSD"
    assert hass.states.get(default_sensor.entity_id) is not None
    assert hass.states.get(default_sensor.entity_id).state == "unknown"
    assert hass.states.get(optional_sensor.entity_id) is None


async def test_precreated_optional_sensor_keeps_catalog_name_and_unit(
    hass: HomeAssistant,
    mock_config_entry: MockConfigEntry,
) -> None:
    """A catalog sensor without data still uses the Health name and unit."""
    await _setup(hass, mock_config_entry)
    registry = er.async_get(hass)
    entity_id = registry.async_get_entity_id(
        "sensor", DOMAIN, f"{mock_config_entry.entry_id}_dietaryVitaminC"
    )
    assert entity_id is not None
    registry.async_update_entity(entity_id, disabled_by=None)
    assert await hass.config_entries.async_reload(mock_config_entry.entry_id)
    await hass.async_block_till_done()
    state = hass.states.get(entity_id)
    assert state is not None
    assert state.attributes.get("friendly_name") == "Apple Health Dietary Vitamin C"
    assert state.attributes.get("unit_of_measurement") == "mg"


async def test_option_on_keeps_empty_optional_sensors_disabled(
    hass: HomeAssistant,
    mock_config_entry: MockConfigEntry,
) -> None:
    """The data option does not enable catalog sensors that have no synced value."""
    mock_config_entry.add_to_hass(hass)
    hass.config_entries.async_update_entry(
        mock_config_entry,
        options={CONF_ENABLE_SENSORS_WITH_DATA: True},
    )
    assert await hass.config_entries.async_setup(mock_config_entry.entry_id)
    await hass.async_block_till_done()

    optional_sensor = _registry_entry(hass, mock_config_entry, "headache")
    default_sensor = _registry_entry(hass, mock_config_entry, "stepCount")
    assert optional_sensor.disabled_by is not None
    assert default_sensor.disabled_by is None


async def test_option_on_enables_optional_sensor_after_first_sync(
    hass: HomeAssistant,
    hass_client: ClientSessionGenerator,
    mock_config_entry: MockConfigEntry,
    webhook_id: str,
    secret: str,
    sync_payload: dict[str, Any],
) -> None:
    """A later sync enables a pre-created optional sensor when the option is on."""
    mock_config_entry.add_to_hass(hass)
    hass.config_entries.async_update_entry(
        mock_config_entry,
        options={CONF_ENABLE_SENSORS_WITH_DATA: True},
    )
    assert await hass.config_entries.async_setup(mock_config_entry.entry_id)
    await hass.async_block_till_done()

    optional_sensor = _registry_entry(hass, mock_config_entry, "headache")
    assert optional_sensor.disabled_by is not None
    rmssd = _registry_entry(hass, mock_config_entry, "heartRateVariabilityRMSSD")
    assert rmssd.original_name == "Heart Rate Variability RMSSD"

    payload = dict(sync_payload)
    payload["metrics"] = [
        *sync_payload["metrics"],
        {
            "id": "headache",
            "name": "Headache",
            "value": 1,
            "unit": "value",
            "aggregation": "categoryLatest",
        },
    ]
    client = await hass_client()
    response = await client.post(
        f"/api/webhook/{webhook_id}",
        json=payload,
        headers={"Authorization": f"Bearer {secret}"},
    )
    assert response.status == 200
    await hass.async_block_till_done()

    optional_sensor = _registry_entry(hass, mock_config_entry, "headache")
    assert optional_sensor.disabled_by is None
    state = hass.states.get(optional_sensor.entity_id)
    assert state is not None
    assert state.state == "Not Present"
