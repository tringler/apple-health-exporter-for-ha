"""Reload Apple Health after newly enabled metric sensors."""

from __future__ import annotations

from homeassistant.core import HomeAssistant

from .coordinator import AppleHealthConfigEntry


def reload_after_enabling_sensors(
    hass: HomeAssistant, entry: AppleHealthConfigEntry
) -> None:
    """Reload the config entry so newly enabled sensors can load."""
    hass.async_create_task(
        hass.config_entries.async_reload(entry.entry_id),
        f"reload apple health after enabling sensors {entry.entry_id}",
    )
