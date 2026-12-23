"""Cleanup for the device identifier used before the config entry id became stable."""

from __future__ import annotations

from homeassistant.core import HomeAssistant
from homeassistant.helpers import device_registry as dr
from homeassistant.helpers import entity_registry as er

from .const import DOMAIN


def remove_legacy_iphone_device(
    hass: HomeAssistant,
    entry_id: str,
    vendor_id: str,
) -> None:
    """Drop the legacy iPhone device when no entities still belong to it."""
    if not vendor_id or vendor_id == entry_id:
        return

    registry = dr.async_get(hass)
    legacy = registry.async_get_device_by_identifier((DOMAIN, vendor_id), entry_id)
    if legacy is None:
        return
    if (DOMAIN, entry_id) in legacy.identifiers:
        return

    entity_registry = er.async_get(hass)
    attached = er.async_entries_for_device(
        entity_registry,
        legacy.id,
        include_disabled_entities=True,
    )
    if attached:
        return
    registry.async_remove_device(legacy.id)
