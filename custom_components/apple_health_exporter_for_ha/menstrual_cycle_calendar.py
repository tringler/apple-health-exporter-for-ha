"""Calendar entity for menstrual periods."""

from __future__ import annotations

from datetime import datetime

from homeassistant.components.calendar import CalendarEntity, CalendarEvent
from homeassistant.core import HomeAssistant
from homeassistant.util import dt as dt_util

from .coordinator import AppleHealthCoordinator
from .entity import AppleHealthEntity
from .menstrual_cycle_calendar_event import menstrual_cycle_calendar_event
from .menstrual_periods import menstrual_periods


class AppleHealthMenstrualCycleCalendar(AppleHealthEntity, CalendarEntity):
    """Calendar that lists every stored menstrual period."""

    _attr_translation_key = "menstrual_cycle"

    def __init__(self, coordinator: AppleHealthCoordinator) -> None:
        """Create the menstrual cycle calendar."""
        super().__init__(coordinator, "menstrual_cycle")
        self._attr_entity_registry_enabled_default = False

    @property
    def event(self) -> CalendarEvent | None:
        """Return the current or next menstrual period event."""
        now = dt_util.now()
        periods = menstrual_periods(self.coordinator.menstrual_flow)
        upcoming = [
            menstrual_cycle_calendar_event(period)
            for period in periods
            if period.end >= now
        ]
        if upcoming:
            return min(upcoming, key=lambda item: item.start)
        if not periods:
            return None
        return menstrual_cycle_calendar_event(periods[-1])

    async def async_get_events(
        self,
        hass: HomeAssistant,
        start_date: datetime,
        end_date: datetime,
    ) -> list[CalendarEvent]:
        """Return menstrual periods that overlap the requested range."""
        events = [
            menstrual_cycle_calendar_event(period)
            for period in menstrual_periods(self.coordinator.menstrual_flow)
            if period.end >= start_date and period.start <= end_date
        ]
        return sorted(events, key=lambda item: item.start)
