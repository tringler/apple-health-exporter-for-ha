# File: test_enable_sensors_with_data.py
# Description: Tests enabling Apple Health metric sensors that already have synced data.

"""Enable-sensors-with-data tests."""

from __future__ import annotations

from types import SimpleNamespace

from pytest_homeassistant.common import MockConfigEntry

from custom_components.apple_health_exporter_for_ha.const import DOMAIN
from custom_components.apple_health_exporter_for_ha.enable_metric_sensors_with_data import (
    enable_metric_sensors_with_data,
)
from custom_components.apple_health_exporter_for_ha.enable_sensors_with_data_enabled import (
    enable_sensors_with_data_enabled,
)
from homeassistant.core import HomeAssistant
from homeassistant.helpers import entity_registry as er


async def test_enable_metric_sensors_with_data_turns_on_integration_disabled_metrics(
    hass: HomeAssistant,
    mock_config_entry: MockConfigEntry,
) -> None:
    """Optional metric sensors disabled by the integration are enabled again."""
    mock_config_entry.add_to_hass(hass)
    mock_config_entry.runtime_data = SimpleNamespace(metrics={"headache": object()})
    registry = er.async_get(hass)
    headache = registry.async_get_or_create(
        "sensor",
        DOMAIN,
        f"{mock_config_entry.entry_id}_headache",
        config_entry=mock_config_entry,
        suggested_object_id="headache",
        disabled_by=er.RegistryEntryDisabler.INTEGRATION,
    )
    steps = registry.async_get_or_create(
        "sensor",
        DOMAIN,
        f"{mock_config_entry.entry_id}_stepCount",
        config_entry=mock_config_entry,
        suggested_object_id="step_count",
    )
    assert enable_metric_sensors_with_data(hass, mock_config_entry)
    headache_entry = registry.async_get(headache.entity_id)
    steps_entry = registry.async_get(steps.entity_id)
    assert headache_entry is not None
    assert steps_entry is not None
    assert headache_entry.disabled_by is None
    assert steps_entry.disabled_by is None


async def test_enable_metric_sensors_with_data_skips_metrics_without_data(
    hass: HomeAssistant,
    mock_config_entry: MockConfigEntry,
) -> None:
    """A catalog sensor without a synced value stays disabled."""
    mock_config_entry.add_to_hass(hass)
    mock_config_entry.runtime_data = SimpleNamespace(metrics={})
    registry = er.async_get(hass)
    headache = registry.async_get_or_create(
        "sensor",
        DOMAIN,
        f"{mock_config_entry.entry_id}_headache",
        config_entry=mock_config_entry,
        suggested_object_id="headache",
        disabled_by=er.RegistryEntryDisabler.INTEGRATION,
    )
    assert not enable_metric_sensors_with_data(hass, mock_config_entry)
    headache_entry = registry.async_get(headache.entity_id)
    assert headache_entry is not None
    assert headache_entry.disabled_by is er.RegistryEntryDisabler.INTEGRATION


async def test_enable_metric_sensors_with_data_keeps_user_disabled_metrics(
    hass: HomeAssistant,
    mock_config_entry: MockConfigEntry,
) -> None:
    """A metric the user disabled stays disabled."""
    mock_config_entry.add_to_hass(hass)
    mock_config_entry.runtime_data = SimpleNamespace(metrics={"headache": object()})
    registry = er.async_get(hass)
    headache = registry.async_get_or_create(
        "sensor",
        DOMAIN,
        f"{mock_config_entry.entry_id}_headache",
        config_entry=mock_config_entry,
        suggested_object_id="headache",
        disabled_by=er.RegistryEntryDisabler.USER,
    )
    enable_metric_sensors_with_data(hass, mock_config_entry)
    headache_entry = registry.async_get(headache.entity_id)
    assert headache_entry is not None
    assert headache_entry.disabled_by is er.RegistryEntryDisabler.USER


def test_enable_sensors_with_data_enabled_reads_the_option(
    hass: HomeAssistant,
    mock_config_entry: MockConfigEntry,
) -> None:
    """The helper is false until the option is stored."""
    assert not enable_sensors_with_data_enabled(mock_config_entry)
    mock_config_entry.add_to_hass(hass)
    hass.config_entries.async_update_entry(
        mock_config_entry,
        options={"enable_sensors_with_data": True},
    )
    assert enable_sensors_with_data_enabled(mock_config_entry)
