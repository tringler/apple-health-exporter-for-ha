"""Calendar event mapping for menstrual periods."""

from __future__ import annotations

from datetime import timedelta

from homeassistant.components.calendar import CalendarEvent

from .menstrual_periods import MenstrualPeriod


def menstrual_cycle_calendar_event(period: MenstrualPeriod) -> CalendarEvent:
    """Return a calendar event for one menstrual period."""
    end = period.end if period.end > period.start else period.start + timedelta(days=1)
    flow_labels = ", ".join(flow.capitalize() for flow in period.flows)
    description_lines = [f"Flow: {flow_labels}"]
    if period.cycle_length_days is not None:
        description_lines.append(f"Cycle length: {period.cycle_length_days:.0f} d")
    return CalendarEvent(
        start=period.start,
        end=end,
        summary="Menstrual flow",
        description="\n".join(description_lines),
        uid=f"menstrual-{period.start.isoformat()}",
    )
