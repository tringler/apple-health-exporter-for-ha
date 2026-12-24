"""Calendar platform for Apple Health workouts, sleep, sexual activity, and menstrual cycles."""

from __future__ import annotations

from datetime import datetime

from homeassistant.components.calendar import CalendarEntity, CalendarEvent
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback
from homeassistant.util import dt as dt_util

from .coordinator import AppleHealthConfigEntry, AppleHealthCoordinator
from .entity import AppleHealthEntity
from .menstrual_cycle_calendar import AppleHealthMenstrualCycleCalendar
from .sexual_activity_calendar import AppleHealthSexualActivityCalendar
from .sleep_calendar import AppleHealthSleepCalendar
from .workout_calendar_event import workout_calendar_event

PARALLEL_UPDATES = 0


async def async_setup_entry(
    hass: HomeAssistant,
    entry: AppleHealthConfigEntry,
    async_add_entities: AddConfigEntryEntitiesCallback,
) -> None:
    """Set up the workout, sleep, sexual activity, and menstrual cycle calendars."""
    async_add_entities(
        [
            AppleHealthWorkoutCalendar(entry.runtime_data),
            AppleHealthSleepCalendar(entry.runtime_data),
            AppleHealthSexualActivityCalendar(entry.runtime_data),
            AppleHealthMenstrualCycleCalendar(entry.runtime_data),
        ]
    )


class AppleHealthWorkoutCalendar(AppleHealthEntity, CalendarEntity):
    """Calendar that lists every stored workout."""

    _attr_translation_key = "workouts"

    def __init__(self, coordinator: AppleHealthCoordinator) -> None:
        """Create the workout calendar."""
        super().__init__(coordinator, "workouts")

    @property
    def event(self) -> CalendarEvent | None:
        """Return the current or next workout event."""
        now = dt_util.now()
        upcoming = [
            workout_calendar_event(workout)
            for workout in self.coordinator.workouts.values()
            if workout.end >= now
        ]
        if upcoming:
            return min(upcoming, key=lambda item: item.start)
        latest = self.coordinator.latest_workout()
        if latest is None:
            return None
        return workout_calendar_event(latest)

    async def async_get_events(
        self,
        hass: HomeAssistant,
        start_date: datetime,
        end_date: datetime,
    ) -> list[CalendarEvent]:
        """Return workouts that overlap the requested range."""
        events = [
            workout_calendar_event(workout)
            for workout in self.coordinator.workouts.values()
            if workout.end >= start_date and workout.start <= end_date
        ]
        return sorted(events, key=lambda item: item.start)
