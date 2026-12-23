"""Last menstrual period start sensor."""

from __future__ import annotations

from datetime import datetime

from homeassistant.components.sensor import SensorEntity

from .coordinator import AppleHealthCoordinator
from .entity import AppleHealthEntity
from .last_period_start import last_period_start
from .menstrual_cycle_catalog import LAST_PERIOD_START


class AppleHealthLastPeriodStartSensor(AppleHealthEntity, SensorEntity):
    """Shows when the newest menstrual period started."""

    def __init__(self, coordinator: AppleHealthCoordinator) -> None:
        """Create the last period start sensor."""
        super().__init__(coordinator, "last_period_start")
        self._attr_translation_key = LAST_PERIOD_START.translation_key
        self._attr_device_class = LAST_PERIOD_START.device_class
        self._attr_state_class = LAST_PERIOD_START.state_class
        self._attr_native_unit_of_measurement = LAST_PERIOD_START.unit
        self._attr_entity_registry_enabled_default = False

    @property
    def native_value(self) -> datetime | None:
        """Return the start of the newest menstrual period."""
        return last_period_start(self.coordinator.menstrual_flow)
