"""Last menstrual cycle duration sensor."""

from __future__ import annotations

from homeassistant.components.sensor import SensorEntity

from .coordinator import AppleHealthCoordinator
from .entity import AppleHealthEntity
from .menstrual_cycle_length_days import menstrual_cycle_length_days
from .menstrual_cycle_catalog import LAST_MENSTRUAL_CYCLE_DURATION
from .reading_uses_whole_number import reading_uses_whole_number


class AppleHealthLastMenstrualCycleDurationSensor(AppleHealthEntity, SensorEntity):
    """Shows how many days the last completed menstrual cycle lasted."""

    def __init__(self, coordinator: AppleHealthCoordinator) -> None:
        """Create the last menstrual cycle duration sensor."""
        super().__init__(coordinator, "last_menstrual_cycle_duration")
        self._attr_translation_key = LAST_MENSTRUAL_CYCLE_DURATION.translation_key
        self._attr_device_class = LAST_MENSTRUAL_CYCLE_DURATION.device_class
        self._attr_state_class = LAST_MENSTRUAL_CYCLE_DURATION.state_class
        self._attr_native_unit_of_measurement = LAST_MENSTRUAL_CYCLE_DURATION.unit
        self._attr_entity_registry_enabled_default = False
        if reading_uses_whole_number(
            "last_menstrual_cycle_duration", LAST_MENSTRUAL_CYCLE_DURATION.unit
        ):
            self._attr_suggested_display_precision = 0

    @property
    def native_value(self) -> float | None:
        """Return the last completed cycle length in days."""
        return menstrual_cycle_length_days(self.coordinator.menstrual_flow)
