"""Remember that optional menstrual cycle entities were reset once."""

from __future__ import annotations

from homeassistant.core import HomeAssistant

from .coordinator import AppleHealthConfigEntry
from .menstrual_cycle_entities_registered import menstrual_cycle_entities_registered
from .menstrual_cycle_entity_keys import MENSTRUAL_CYCLE_OPTIONAL_FLAG


def mark_menstrual_cycle_optional_applied(
    hass: HomeAssistant, entry: AppleHealthConfigEntry
) -> None:
    """Store the optional reset after the menstrual cycle entities exist."""
    if entry.data.get(MENSTRUAL_CYCLE_OPTIONAL_FLAG):
        return
    if not menstrual_cycle_entities_registered(hass, entry):
        return
    hass.config_entries.async_update_entry(
        entry,
        data={**entry.data, MENSTRUAL_CYCLE_OPTIONAL_FLAG: True},
    )
