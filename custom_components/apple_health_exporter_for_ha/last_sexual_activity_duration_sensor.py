"""Last sexual activity duration sensor."""

from __future__ import annotations

from homeassistant.components.sensor import SensorEntity

from .coordinator import AppleHealthCoordinator
from .entity import AppleHealthEntity
from .latest_sexual_activity import latest_sexual_activity
from .metric_catalog import LAST_SEXUAL_ACTIVITY_DURATION
from .reading_uses_whole_number import reading_uses_whole_number
from .sexual_activity_duration import sexual_activity_duration


class AppleHealthLastSexualActivityDurationSensor(AppleHealthEntity, SensorEntity):
    """Shows how long the newest sexual activity sample lasted, if Health stored a range."""

    def __init__(self, coordinator: AppleHealthCoordinator) -> None:
        """Create the last sexual activity duration sensor."""
        super().__init__(coordinator, "last_sexual_activity_duration")
        self._attr_translation_key = LAST_SEXUAL_ACTIVITY_DURATION.translation_key
        self._attr_device_class = LAST_SEXUAL_ACTIVITY_DURATION.device_class
        self._attr_state_class = LAST_SEXUAL_ACTIVITY_DURATION.state_class
        self._attr_native_unit_of_measurement = LAST_SEXUAL_ACTIVITY_DURATION.unit
        self._attr_entity_registry_enabled_default = False
        if reading_uses_whole_number(
            "last_sexual_activity_duration", LAST_SEXUAL_ACTIVITY_DURATION.unit
        ):
            self._attr_suggested_display_precision = 0

    @property
    def native_value(self) -> float | None:
        """Return the duration of the newest stored sample in minutes."""
        latest = latest_sexual_activity(self.coordinator.sexual_activity)
        if latest is None:
            return None
        return sexual_activity_duration(latest)

    @property
    def extra_state_attributes(self) -> dict[str, str | bool | float]:
        """Return timing and protection details for the newest sample."""
        latest = latest_sexual_activity(self.coordinator.sexual_activity)
        if latest is None:
            return {}
        attributes: dict[str, str | bool | float] = {
            "start": latest.start.isoformat(),
            "end": latest.end.isoformat(),
            "sample_uuid": latest.uuid,
        }
        duration = sexual_activity_duration(latest)
        if duration is not None:
            attributes["duration_min"] = duration
        if latest.protection_used is not None:
            attributes["protection_used"] = latest.protection_used
        return attributes
