"""Remove the unused Sexual Activity metric sensor."""

from __future__ import annotations

from homeassistant.core import HomeAssistant
from homeassistant.helpers import entity_registry as er

from .const import DOMAIN
from .coordinator import AppleHealthConfigEntry


def remove_sexual_activity_metric_sensor(
    hass: HomeAssistant, entry: AppleHealthConfigEntry
) -> None:
    """Drop the Sexual Activity metric sensor if it is still registered."""
    registry = er.async_get(hass)
    entity_id = registry.async_get_entity_id(
        "sensor", DOMAIN, f"{entry.entry_id}_sexualActivity"
    )
    if entity_id is None:
        return
    registry.async_remove(entity_id)
