"""Calendar event mapping for sleep segments."""

from __future__ import annotations

from homeassistant.components.calendar import CalendarEvent

from .sync_models import SleepSegment

_PHASE_LABELS: dict[str, str] = {
    "core": "Core Sleep",
    "deep": "Deep Sleep",
    "rem": "REM Sleep",
    "awake": "Awake",
}


def sleep_segment_calendar_event(
    segment: SleepSegment, index: int
) -> CalendarEvent:
    """Return a calendar event for one sleep segment.

    Parameters:
        segment: The sleep segment to represent.
        index: Position of the segment within the night for a stable UID.

    Returns:
        A calendar event with the phase as the summary.
    """
    phase = _PHASE_LABELS.get(segment.phase, segment.phase.capitalize())
    duration_min = (segment.end - segment.start).total_seconds() / 60.0
    description = f"Duration: {duration_min:.0f} min"
    return CalendarEvent(
        start=segment.start,
        end=segment.end,
        summary=phase,
        description=description,
        uid=f"sleep-segment-{index}-{segment.start.isoformat()}",
    )
