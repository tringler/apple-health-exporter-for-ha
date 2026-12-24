# File: test_high_sensitive_sensors.py
# Description: Tests the option that enables sexual activity and menstrual cycle entities.

"""High-sensitive sensor option tests."""

from __future__ import annotations

from datetime import UTC, datetime

from pytest_homeassistant.common import MockConfigEntry

from custom_components.apple_health_exporter_for_ha.const import (
    CONF_ENABLE_HIGH_SENSITIVE_SENSORS,
    CONF_ENABLE_SENSORS_WITH_DATA,
    DOMAIN,
)
from custom_components.apple_health_exporter_for_ha.coordinator import (
    AppleHealthCoordinator,
)
from custom_components.apple_health_exporter_for_ha.enable_high_sensitive_entities import (
    enable_high_sensitive_entities,
)
from custom_components.apple_health_exporter_for_ha.enable_high_sensitive_sensors_enabled import (
    enable_high_sensitive_sensors_enabled,
)
from custom_components.apple_health_exporter_for_ha.sync_models import (
    MenstrualFlowRecord,
    SexualActivityRecord,
)
from homeassistant.core import HomeAssistant
from homeassistant.helpers import entity_registry as er

SEXUAL_ACTIVITY_ENTITIES = (
    ("sensor", "last_sexual_activity"),
    ("sensor", "last_sexual_activity_duration"),
    ("calendar", "sexual_activity"),
)
MENSTRUAL_CYCLE_ENTITIES = (
    ("sensor", "last_menstrual_cycle_duration"),
    ("sensor", "last_period_start"),
    ("calendar", "menstrual_cycle"),
)
HIGH_SENSITIVE_ENTITIES = SEXUAL_ACTIVITY_ENTITIES + MENSTRUAL_CYCLE_ENTITIES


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


async def test_high_sensitive_option_keeps_empty_entities_disabled(
    hass: HomeAssistant,
    mock_config_entry: MockConfigEntry,
) -> None:
    """Turning on the option without synced data keeps all sensitive entities disabled."""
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
        assert registry_entry.disabled_by is not None
        assert hass.states.get(entity_id) is None
    assert await hass.config_entries.async_unload(mock_config_entry.entry_id)


async def test_high_sensitive_option_enables_only_categories_with_data(
    hass: HomeAssistant,
    mock_config_entry: MockConfigEntry,
) -> None:
    """Only sensitive categories that actually have synced records are enabled."""
    mock_config_entry.add_to_hass(hass)
    coordinator = AppleHealthCoordinator(hass, mock_config_entry)
    coordinator.sexual_activity["sa-1"] = SexualActivityRecord(
        uuid="sa-1",
        start=datetime(2026, 12, 20, 21, 0, tzinfo=UTC),
        end=datetime(2026, 12, 20, 21, 15, tzinfo=UTC),
        protection_used=True,
    )
    mock_config_entry.runtime_data = coordinator

    registry = er.async_get(hass)
    sexual_entities = [
        registry.async_get_or_create(
            domain,
            DOMAIN,
            f"{mock_config_entry.entry_id}_{key}",
            config_entry=mock_config_entry,
            disabled_by=er.RegistryEntryDisabler.INTEGRATION,
        )
        for domain, key in SEXUAL_ACTIVITY_ENTITIES
    ]
    menstrual_entities = [
        registry.async_get_or_create(
            domain,
            DOMAIN,
            f"{mock_config_entry.entry_id}_{key}",
            config_entry=mock_config_entry,
            disabled_by=er.RegistryEntryDisabler.INTEGRATION,
        )
        for domain, key in MENSTRUAL_CYCLE_ENTITIES
    ]

    assert enable_high_sensitive_entities(hass, mock_config_entry)
    for entity in sexual_entities:
        entry = registry.async_get(entity.entity_id)
        assert entry is not None and entry.disabled_by is None
    for entity in menstrual_entities:
        entry = registry.async_get(entity.entity_id)
        assert entry is not None and entry.disabled_by is er.RegistryEntryDisabler.INTEGRATION


async def test_enable_high_sensitive_entities_turns_on_integration_disabled_entities(
    hass: HomeAssistant,
    mock_config_entry: MockConfigEntry,
) -> None:
    """Integration-disabled sexual and cycle entities are enabled when data exists."""
    mock_config_entry.add_to_hass(hass)
    coordinator = AppleHealthCoordinator(hass, mock_config_entry)
    coordinator.sexual_activity["sa-1"] = SexualActivityRecord(
        uuid="sa-1",
        start=datetime(2026, 12, 20, 21, 0, tzinfo=UTC),
        end=datetime(2026, 12, 20, 21, 15, tzinfo=UTC),
        protection_used=True,
    )
    coordinator.menstrual_flow["mf-1"] = MenstrualFlowRecord(
        uuid="mf-1",
        start=datetime(2026, 12, 1, 8, 0, tzinfo=UTC),
        end=datetime(2026, 12, 1, 8, 0, tzinfo=UTC),
        flow="light",
        cycle_start=True,
    )
    mock_config_entry.runtime_data = coordinator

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


async def test_enable_high_sensitive_entities_returns_false_without_coordinator(
    hass: HomeAssistant,
    mock_config_entry: MockConfigEntry,
) -> None:
    """Missing runtime coordinator does not enable any sensitive entity."""
    assert not enable_high_sensitive_entities(hass, mock_config_entry)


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
