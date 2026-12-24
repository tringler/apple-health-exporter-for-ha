"""Calendar entity for sleep phase segments."""

from __future__ import annotations

from datetime import datetime

from homeassistant.components.calendar import CalendarEntity, CalendarEvent
from homeassistant.core import HomeAssistant
from homeassistant.util import dt as dt_util

from .coordinator import AppleHealthCoordinator
from .entity import AppleHealthEntity
from .sleep_calendar_event import sleep_segment_calendar_event


class AppleHealthSleepCalendar(AppleHealthEntity, CalendarEntity):
    """Calendar that lists sleep phase segments from the last night."""

    _attr_translation_key = "sleep_calendar"

    def __init__(self, coordinator: AppleHealthCoordinator) -> None:
        """Create the sleep calendar."""
        super().__init__(coordinator, "sleep_calendar")
        self._attr_entity_registry_enabled_default = False

    @property
    def event(self) -> CalendarEvent | None:
        """Return the current or most recent sleep segment event."""
        summary = self.coordinator.sleep
        if summary is None:
            return None
        now = dt_util.now()
        events = [
            sleep_segment_calendar_event(segment, index)
            for index, segment in enumerate(summary.segments)
        ]
        # Prefer a segment that is currently happening.
        for ev in events:
            if ev.start <= now <= ev.end:
                return ev
        # Otherwise return the most recent past segment.
        past = [ev for ev in events if ev.end <= now]
        if past:
            return max(past, key=lambda ev: ev.end)
        # If nothing is past, return the earliest upcoming segment.
        upcoming = [ev for ev in events if ev.start > now]
        if upcoming:
            return min(upcoming, key=lambda ev: ev.start)
        return events[-1] if events else None

    async def async_get_events(
        self,
        hass: HomeAssistant,
        start_date: datetime,
        end_date: datetime,
    ) -> list[CalendarEvent]:
        """Return sleep segments that overlap the requested range."""
        summary = self.coordinator.sleep
        if summary is None:
            return []
        events = [
            sleep_segment_calendar_event(segment, index)
            for index, segment in enumerate(summary.segments)
            if segment.end >= start_date and segment.start <= end_date
        ]
        return sorted(events, key=lambda ev: ev.start)
