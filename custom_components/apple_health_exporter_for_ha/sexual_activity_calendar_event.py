"""Calendar event mapping for sexual activity samples."""

from __future__ import annotations

from datetime import timedelta

from homeassistant.components.calendar import CalendarEvent

from .sexual_activity_duration import sexual_activity_duration
from .sync_models import SexualActivityRecord


def sexual_activity_calendar_event(sample: SexualActivityRecord) -> CalendarEvent:
    """Return a calendar event for one sexual activity sample.

    Instant Health samples keep a one-minute display window so the calendar can show them.
    """
    end = sample.end if sample.end > sample.start else sample.start + timedelta(minutes=1)
    if sample.protection_used is True:
        protection = "Yes"
    elif sample.protection_used is False:
        protection = "No"
    else:
        protection = "Unknown"
    description_lines: list[str] = []
    duration = sexual_activity_duration(sample)
    if duration is not None:
        description_lines.append(f"Duration: {duration:.0f} min")
    description_lines.append(f"Protection used: {protection}")
    return CalendarEvent(
        start=sample.start,
        end=end,
        summary="Sexual Activity",
        description="\n".join(description_lines),
        uid=sample.uuid,
    )
