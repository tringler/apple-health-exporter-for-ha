"""Enable Apple Health metric sensors that have data."""

from __future__ import annotations

from homeassistant.core import HomeAssistant
from homeassistant.helpers import entity_registry as er

from .coordinator import AppleHealthConfigEntry
from .metric_has_synced_data import metric_has_synced_data
from .static_sensor_keys import STATIC_SENSOR_KEYS


def enable_metric_sensors_with_data(
    hass: HomeAssistant, entry: AppleHealthConfigEntry
) -> bool:
    """Enable integration-disabled metric sensors (and sleep calendar) that already have data."""
    registry = er.async_get(hass)
    prefix = f"{entry.entry_id}_"
    enabled = False
    for entity in er.async_entries_for_config_entry(registry, entry.entry_id):
        if not entity.unique_id.startswith(prefix):
            continue
        metric_id = entity.unique_id.removeprefix(prefix)
        if entity.domain == "calendar":
            if metric_id != "sleep_calendar":
                continue
        elif entity.domain != "sensor" or metric_id in STATIC_SENSOR_KEYS:
            continue
        if not metric_has_synced_data(entry, metric_id):
            continue
        if entity.disabled_by is er.RegistryEntryDisabler.INTEGRATION:
            registry.async_update_entity(entity.entity_id, disabled_by=None)
            enabled = True
    return enabled
