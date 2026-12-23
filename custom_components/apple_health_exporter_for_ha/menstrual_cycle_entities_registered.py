"""Check whether optional Apple Health menstrual cycle entities exist."""

from __future__ import annotations

from homeassistant.core import HomeAssistant
from homeassistant.helpers import entity_registry as er

from .coordinator import AppleHealthConfigEntry
from .menstrual_cycle_entity_keys import MENSTRUAL_CYCLE_ENTITY_KEYS


def menstrual_cycle_entities_registered(
    hass: HomeAssistant, entry: AppleHealthConfigEntry
) -> bool:
    """Return True when every menstrual cycle entity is in the registry."""
    registry = er.async_get(hass)
    prefix = f"{entry.entry_id}_"
    found: set[str] = set()
    for entity in er.async_entries_for_config_entry(registry, entry.entry_id):
        if not entity.unique_id.startswith(prefix):
            continue
        entity_key = entity.unique_id.removeprefix(prefix)
        if entity_key in MENSTRUAL_CYCLE_ENTITY_KEYS:
            found.add(entity_key)
    return found == MENSTRUAL_CYCLE_ENTITY_KEYS
