# File: test_high_sensitive_sensors.py
# Description: Tests the option that enables sexual activity and menstrual cycle entities.

"""High-sensitive sensor option tests."""

from __future__ import annotations

from pytest_homeassistant.common import MockConfigEntry

from custom_components.apple_health_exporter_for_ha.const import (
    CONF_ENABLE_HIGH_SENSITIVE_SENSORS,
    CONF_ENABLE_SENSORS_WITH_DATA,
    DOMAIN,
)
from custom_components.apple_health_exporter_for_ha.enable_high_sensitive_entities import (
    enable_high_sensitive_entities,
)
from custom_components.apple_health_exporter_for_ha.enable_high_sensitive_sensors_enabled import (
    enable_high_sensitive_sensors_enabled,
)
from homeassistant.core import HomeAssistant
from homeassistant.helpers import entity_registry as er

HIGH_SENSITIVE_ENTITIES = (
    ("sensor", "last_sexual_activity"),
    ("sensor", "last_sexual_activity_duration"),
    ("calendar", "sexual_activity"),
    ("sensor", "last_menstrual_cycle_duration"),
    ("sensor", "last_period_start"),
    ("calendar", "menstrual_cycle"),
)


def _entity_id(
    hass: HomeAssistant, entry: MockConfigEntry, domain: str, key: str
) -> str:
    """Return the registry id for one high-sensitive entity."""
    entity_id = er.async_get(hass).async_get_entity_id(
        domain, DOMAIN, f"{entry.entry_id}_{key}"
    )
    assert entity_id is not None
    return entity_id


async def test_high_sensitive_entities_stay_disabled_by_default(
    hass: HomeAssistant,
    mock_config_entry: MockConfigEntry,
) -> None:
    """Sexual activity and menstrual cycle entities stay disabled without the option."""
    mock_config_entry.add_to_hass(hass)
    hass.config_entries.async_update_entry(
        mock_config_entry, options={CONF_ENABLE_SENSORS_WITH_DATA: True}
    )
    assert await hass.config_entries.async_setup(mock_config_entry.entry_id)
    await hass.async_block_till_done()

    registry = er.async_get(hass)
    for domain, key in HIGH_SENSITIVE_ENTITIES:
        entity_id = _entity_id(hass, mock_config_entry, domain, key)
        registry_entry = registry.async_get(entity_id)
        assert registry_entry is not None
        assert registry_entry.disabled_by is not None
        assert hass.states.get(entity_id) is None
    assert await hass.config_entries.async_unload(mock_config_entry.entry_id)


async def test_high_sensitive_option_enables_sexual_and_cycle_entities(
    hass: HomeAssistant,
    mock_config_entry: MockConfigEntry,
) -> None:
    """Turning on the option enables the dedicated sexual and cycle entities."""
    mock_config_entry.add_to_hass(hass)
    assert await hass.config_entries.async_setup(mock_config_entry.entry_id)
    await hass.async_block_till_done()

    hass.config_entries.async_update_entry(
        mock_config_entry,
        options={CONF_ENABLE_HIGH_SENSITIVE_SENSORS: True},
    )
    assert await hass.config_entries.async_reload(mock_config_entry.entry_id)
    await hass.async_block_till_done()

    registry = er.async_get(hass)
    for domain, key in HIGH_SENSITIVE_ENTITIES:
        entity_id = _entity_id(hass, mock_config_entry, domain, key)
        registry_entry = registry.async_get(entity_id)
        assert registry_entry is not None
        assert registry_entry.disabled_by is None
        assert hass.states.get(entity_id) is not None
    assert await hass.config_entries.async_unload(mock_config_entry.entry_id)


async def test_enable_high_sensitive_entities_turns_on_integration_disabled_entities(
    hass: HomeAssistant,
    mock_config_entry: MockConfigEntry,
) -> None:
    """Integration-disabled sexual and cycle entities are enabled again."""
    mock_config_entry.add_to_hass(hass)
    registry = er.async_get(hass)
    last = registry.async_get_or_create(
        "sensor",
        DOMAIN,
        f"{mock_config_entry.entry_id}_last_sexual_activity",
        config_entry=mock_config_entry,
        suggested_object_id="last_sexual_activity",
        disabled_by=er.RegistryEntryDisabler.INTEGRATION,
    )
    calendar = registry.async_get_or_create(
        "calendar",
        DOMAIN,
        f"{mock_config_entry.entry_id}_menstrual_cycle",
        config_entry=mock_config_entry,
        suggested_object_id="menstrual_cycle",
        disabled_by=er.RegistryEntryDisabler.INTEGRATION,
    )
    steps = registry.async_get_or_create(
        "sensor",
        DOMAIN,
        f"{mock_config_entry.entry_id}_stepCount",
        config_entry=mock_config_entry,
        suggested_object_id="step_count",
        disabled_by=er.RegistryEntryDisabler.INTEGRATION,
    )
    assert enable_high_sensitive_entities(hass, mock_config_entry)
    last_entry = registry.async_get(last.entity_id)
    calendar_entry = registry.async_get(calendar.entity_id)
    steps_entry = registry.async_get(steps.entity_id)
    assert last_entry is not None
    assert calendar_entry is not None
    assert steps_entry is not None
    assert last_entry.disabled_by is None
    assert calendar_entry.disabled_by is None
    assert steps_entry.disabled_by is er.RegistryEntryDisabler.INTEGRATION


async def test_enable_high_sensitive_entities_keeps_user_disabled_entities(
    hass: HomeAssistant,
    mock_config_entry: MockConfigEntry,
) -> None:
    """A high-sensitive entity the user disabled stays disabled."""
    mock_config_entry.add_to_hass(hass)
    registry = er.async_get(hass)
    last = registry.async_get_or_create(
        "sensor",
        DOMAIN,
        f"{mock_config_entry.entry_id}_last_period_start",
        config_entry=mock_config_entry,
        suggested_object_id="last_period_start",
        disabled_by=er.RegistryEntryDisabler.USER,
    )
    enable_high_sensitive_entities(hass, mock_config_entry)
    last_entry = registry.async_get(last.entity_id)
    assert last_entry is not None
    assert last_entry.disabled_by is er.RegistryEntryDisabler.USER


def test_enable_high_sensitive_sensors_enabled_reads_the_option(
    hass: HomeAssistant,
    mock_config_entry: MockConfigEntry,
) -> None:
    """The helper is false until the option is stored."""
    assert not enable_high_sensitive_sensors_enabled(mock_config_entry)
    mock_config_entry.add_to_hass(hass)
    hass.config_entries.async_update_entry(
        mock_config_entry,
        options={CONF_ENABLE_HIGH_SENSITIVE_SENSORS: True},
    )
    assert enable_high_sensitive_sensors_enabled(mock_config_entry)
