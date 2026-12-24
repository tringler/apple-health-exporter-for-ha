"""Enable Apple Health sexual activity and menstrual cycle entities that have data."""

from __future__ import annotations

from homeassistant.core import HomeAssistant
from homeassistant.helpers import entity_registry as er

from .coordinator import AppleHealthConfigEntry
from .menstrual_cycle_entity_keys import MENSTRUAL_CYCLE_ENTITY_KEYS
from .sexual_activity_entity_keys import SEXUAL_ACTIVITY_ENTITY_KEYS


def enable_high_sensitive_entities(
    hass: HomeAssistant, entry: AppleHealthConfigEntry
) -> bool:
    """Enable integration-disabled sensitive entities only when synced data exists."""
    coordinator = getattr(entry, "runtime_data", None)
    if coordinator is None:
        return False

    eligible_keys: set[str] = set()
    if coordinator.sexual_activity:
        eligible_keys.update(SEXUAL_ACTIVITY_ENTITY_KEYS)
    if coordinator.menstrual_flow:
        eligible_keys.update(MENSTRUAL_CYCLE_ENTITY_KEYS)
    if not eligible_keys:
        return False

    registry = er.async_get(hass)
    prefix = f"{entry.entry_id}_"
    enabled = False
    for entity in er.async_entries_for_config_entry(registry, entry.entry_id):
        if not entity.unique_id.startswith(prefix):
            continue
        entity_key = entity.unique_id.removeprefix(prefix)
        if entity_key not in eligible_keys:
            continue
        if entity.disabled_by is er.RegistryEntryDisabler.INTEGRATION:
            registry.async_update_entity(entity.entity_id, disabled_by=None)
            enabled = True
    return enabled
