"""Last sexual activity sensor."""

from __future__ import annotations

from datetime import datetime

from homeassistant.components.sensor import SensorEntity

from .coordinator import AppleHealthCoordinator
from .entity import AppleHealthEntity
from .latest_sexual_activity import latest_sexual_activity
from .metric_catalog import LAST_SEXUAL_ACTIVITY
from .sexual_activity_duration import sexual_activity_duration


class AppleHealthLastSexualActivitySensor(AppleHealthEntity, SensorEntity):
    """Shows when the newest sexual activity sample ended."""

    def __init__(self, coordinator: AppleHealthCoordinator) -> None:
        """Create the last sexual activity sensor."""
        super().__init__(coordinator, "last_sexual_activity")
        self._attr_translation_key = LAST_SEXUAL_ACTIVITY.translation_key
        self._attr_device_class = LAST_SEXUAL_ACTIVITY.device_class
        self._attr_state_class = LAST_SEXUAL_ACTIVITY.state_class
        self._attr_native_unit_of_measurement = LAST_SEXUAL_ACTIVITY.unit
        self._attr_entity_registry_enabled_default = False

    @property
    def native_value(self) -> datetime | None:
        """Return the end time of the newest stored sample."""
        latest = latest_sexual_activity(self.coordinator.sexual_activity)
        if latest is None:
            return None
        return latest.end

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
