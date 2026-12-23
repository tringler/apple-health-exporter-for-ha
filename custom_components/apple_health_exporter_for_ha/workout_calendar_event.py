"""Calendar event mapping for workouts."""

from __future__ import annotations

from homeassistant.components.calendar import CalendarEvent

from .sync_models import WorkoutRecord


def workout_calendar_event(workout: WorkoutRecord) -> CalendarEvent:
    """Return a calendar event for one workout."""
    energy = (
        f"{workout.energy_kcal:.0f} kcal"
        if workout.energy_kcal is not None
        else "energy unknown"
    )
    description = (
        f"Source: {workout.source}\n"
        f"Duration: {workout.duration_min:.0f} min\n"
        f"Energy: {energy}"
    )
    return CalendarEvent(
        start=workout.start,
        end=workout.end,
        summary=f"{workout.activity} ({workout.source})",
        description=description,
        uid=workout.uuid,
    )
