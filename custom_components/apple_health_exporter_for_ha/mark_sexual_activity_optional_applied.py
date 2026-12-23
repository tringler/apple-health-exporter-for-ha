"""Remember that optional sexual activity entities were reset once."""

from __future__ import annotations

from homeassistant.core import HomeAssistant

from .coordinator import AppleHealthConfigEntry
from .sexual_activity_entities_registered import sexual_activity_entities_registered
from .sexual_activity_entity_keys import SEXUAL_ACTIVITY_OPTIONAL_FLAG


def mark_sexual_activity_optional_applied(
    hass: HomeAssistant, entry: AppleHealthConfigEntry
) -> None:
    """Store the optional reset after the sexual activity entities exist."""
    if entry.data.get(SEXUAL_ACTIVITY_OPTIONAL_FLAG):
        return
    if not sexual_activity_entities_registered(hass, entry):
        return
    hass.config_entries.async_update_entry(
        entry,
        data={**entry.data, SEXUAL_ACTIVITY_OPTIONAL_FLAG: True},
    )
