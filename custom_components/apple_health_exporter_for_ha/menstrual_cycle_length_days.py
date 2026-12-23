"""Last completed menstrual cycle length in days."""

from __future__ import annotations

from collections.abc import Mapping

from .menstrual_cycle_starts import menstrual_cycle_starts
from .sync_models import MenstrualFlowRecord


def menstrual_cycle_length_days(
    samples: Mapping[str, MenstrualFlowRecord],
) -> float | None:
    """Return the days between the two newest cycle starts."""
    starts = menstrual_cycle_starts(samples)
    if len(starts) < 2:
        return None
    return float((starts[-1].date() - starts[-2].date()).days)
