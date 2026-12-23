"""Cycle start timestamps from menstrual flow samples."""

from __future__ import annotations

from collections.abc import Mapping
from datetime import datetime, timedelta

from .sync_models import MenstrualFlowRecord


def menstrual_cycle_starts(
    samples: Mapping[str, MenstrualFlowRecord],
) -> list[datetime]:
    """Return cycle start times, using Health metadata or a gap between periods."""
    ordered = sorted(samples.values(), key=lambda item: item.start)
    if any(sample.cycle_start for sample in ordered):
        return [sample.start for sample in ordered if sample.cycle_start]

    starts: list[datetime] = []
    previous_end: datetime | None = None
    for sample in ordered:
        inferred_start = previous_end is None or sample.start - previous_end > timedelta(days=1)
        if inferred_start:
            starts.append(sample.start)
        previous_end = sample.end if previous_end is None else max(previous_end, sample.end)
    return starts
