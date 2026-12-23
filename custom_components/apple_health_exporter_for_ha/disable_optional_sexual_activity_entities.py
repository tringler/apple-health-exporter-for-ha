"""One-time disablement of optional Apple Health sexual activity entities."""

from __future__ import annotations

from homeassistant.core import HomeAssistant
from homeassistant.helpers import entity_registry as er

from .coordinator import AppleHealthConfigEntry
from .sexual_activity_entity_keys import (
    SEXUAL_ACTIVITY_ENTITY_KEYS,
    SEXUAL_ACTIVITY_OPTIONAL_FLAG,
)


def disable_optional_sexual_activity_entities(
    hass: HomeAssistant, entry: AppleHealthConfigEntry
) -> None:
    """Disable existing sexual activity entities until the optional reset is stored."""
    if entry.data.get(SEXUAL_ACTIVITY_OPTIONAL_FLAG):
        return

    registry = er.async_get(hass)
    prefix = f"{entry.entry_id}_"
    for entity in er.async_entries_for_config_entry(registry, entry.entry_id):
        if not entity.unique_id.startswith(prefix):
            continue
        entity_key = entity.unique_id.removeprefix(prefix)
        if entity_key not in SEXUAL_ACTIVITY_ENTITY_KEYS:
            continue
        if entity.disabled_by is None:
            registry.async_update_entity(
                entity.entity_id,
                disabled_by=er.RegistryEntryDisabler.INTEGRATION,
            )
