# File: test_sexual_activity_calendar_event.py
# Description: Tests calendar events built from stored sexual activity samples.

"""Sexual activity calendar event tests."""

from __future__ import annotations

from datetime import UTC, datetime, timedelta

from custom_components.apple_health_exporter_for_ha.sexual_activity_calendar_event import (
    sexual_activity_calendar_event,
)
from custom_components.apple_health_exporter_for_ha.sync_models import SexualActivityRecord


def test_sexual_activity_calendar_event_uses_sample_window() -> None:
    """A sample with a real duration keeps its start and end."""
    start = datetime(2026, 12, 20, 21, 0, tzinfo=UTC)
    end = datetime(2026, 12, 20, 21, 25, tzinfo=UTC)
    event = sexual_activity_calendar_event(
        SexualActivityRecord(
            uuid="sa-1",
            start=start,
            end=end,
            protection_used=False,
        )
    )
    assert event.start == start
    assert event.end == end
    assert event.summary == "Sexual Activity"
    assert event.uid == "sa-1"
    assert "Duration: 25 min" in (event.description or "")
    assert "Protection used: No" in (event.description or "")


def test_sexual_activity_calendar_event_gives_instant_samples_one_minute() -> None:
    """Health samples with the same start and end still form a calendar event."""
    start = datetime(2026, 12, 20, 21, 0, tzinfo=UTC)
    event = sexual_activity_calendar_event(
        SexualActivityRecord(
            uuid="sa-2",
            start=start,
            end=start,
            protection_used=None,
        )
    )
    assert event.end == start + timedelta(minutes=1)
    assert "Duration:" not in (event.description or "")
    assert "Protection used: Unknown" in (event.description or "")
