"""Calendar entity for sexual activity samples."""

from __future__ import annotations

from datetime import datetime

from homeassistant.components.calendar import CalendarEntity, CalendarEvent
from homeassistant.core import HomeAssistant
from homeassistant.util import dt as dt_util

from .coordinator import AppleHealthCoordinator
from .entity import AppleHealthEntity
from .latest_sexual_activity import latest_sexual_activity
from .sexual_activity_calendar_event import sexual_activity_calendar_event


class AppleHealthSexualActivityCalendar(AppleHealthEntity, CalendarEntity):
    """Calendar that lists every stored sexual activity sample."""

    _attr_translation_key = "sexual_activity"

    def __init__(self, coordinator: AppleHealthCoordinator) -> None:
        """Create the sexual activity calendar."""
        super().__init__(coordinator, "sexual_activity")
        self._attr_entity_registry_enabled_default = False

    @property
    def event(self) -> CalendarEvent | None:
        """Return the current or next sexual activity event."""
        now = dt_util.now()
        upcoming = [
            sexual_activity_calendar_event(sample)
            for sample in self.coordinator.sexual_activity.values()
            if sample.end >= now
        ]
        if upcoming:
            return min(upcoming, key=lambda item: item.start)
        latest = latest_sexual_activity(self.coordinator.sexual_activity)
        if latest is None:
            return None
        return sexual_activity_calendar_event(latest)

    async def async_get_events(
        self,
        hass: HomeAssistant,
        start_date: datetime,
        end_date: datetime,
    ) -> list[CalendarEvent]:
        """Return sexual activity samples that overlap the requested range."""
        events = [
            sexual_activity_calendar_event(sample)
            for sample in self.coordinator.sexual_activity.values()
            if sample.end >= start_date and sample.start <= end_date
        ]
        return sorted(events, key=lambda item: item.start)
