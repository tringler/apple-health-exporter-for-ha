"""Newest menstrual period start."""

from __future__ import annotations

from collections.abc import Mapping
from datetime import datetime

from .menstrual_cycle_starts import menstrual_cycle_starts
from .sync_models import MenstrualFlowRecord


def last_period_start(
    samples: Mapping[str, MenstrualFlowRecord],
) -> datetime | None:
    """Return the newest cycle start, if any flow sample exists."""
    starts = menstrual_cycle_starts(samples)
    if not starts:
        return None
    return starts[-1]
