"""Enable Apple Health sexual activity and menstrual cycle entities."""

from __future__ import annotations

from homeassistant.core import HomeAssistant
from homeassistant.helpers import entity_registry as er

from .coordinator import AppleHealthConfigEntry
from .high_sensitive_entity_keys import HIGH_SENSITIVE_ENTITY_KEYS


def enable_high_sensitive_entities(
    hass: HomeAssistant, entry: AppleHealthConfigEntry
) -> bool:
    """Enable integration-disabled sexual activity and menstrual cycle entities."""
    registry = er.async_get(hass)
    prefix = f"{entry.entry_id}_"
    enabled = False
    for entity in er.async_entries_for_config_entry(registry, entry.entry_id):
        if not entity.unique_id.startswith(prefix):
            continue
        entity_key = entity.unique_id.removeprefix(prefix)
        if entity_key not in HIGH_SENSITIVE_ENTITY_KEYS:
            continue
        if entity.disabled_by is er.RegistryEntryDisabler.INTEGRATION:
            registry.async_update_entity(entity.entity_id, disabled_by=None)
            enabled = True
    return enabled
