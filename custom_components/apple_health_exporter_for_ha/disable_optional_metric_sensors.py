"""One-time disablement of optional Apple Health metric sensors."""

from __future__ import annotations

from homeassistant.core import HomeAssistant
from homeassistant.helpers import entity_registry as er

from .coordinator import AppleHealthConfigEntry
from .default_metric_ids import DEFAULT_SENSOR_ENABLEMENT_FLAG
from .metric_enabled_by_default import metric_enabled_by_default
from .static_sensor_keys import STATIC_SENSOR_KEYS


def disable_optional_metric_sensors(
    hass: HomeAssistant, entry: AppleHealthConfigEntry
) -> None:
    """Disable existing optional metric sensors and remember that the reset ran."""
    if entry.data.get(DEFAULT_SENSOR_ENABLEMENT_FLAG):
        return

    registry = er.async_get(hass)
    prefix = f"{entry.entry_id}_"
    for entity in er.async_entries_for_config_entry(registry, entry.entry_id):
        if entity.domain != "sensor" or not entity.unique_id.startswith(prefix):
            continue
        metric_id = entity.unique_id.removeprefix(prefix)
        if metric_id in STATIC_SENSOR_KEYS or metric_enabled_by_default(metric_id):
            continue
        if entity.disabled_by is None:
            registry.async_update_entity(
                entity.entity_id,
                disabled_by=er.RegistryEntryDisabler.INTEGRATION,
            )

    hass.config_entries.async_update_entry(
        entry,
        data={**entry.data, DEFAULT_SENSOR_ENABLEMENT_FLAG: True},
    )
