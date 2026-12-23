"""Grouped menstrual flow periods for the cycle calendar."""

from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass
from datetime import datetime, timedelta

from .sync_models import MenstrualFlowRecord


@dataclass(frozen=True, slots=True)
class MenstrualPeriod:
    """One bleeding period built from consecutive flow samples."""

    start: datetime
    end: datetime
    flows: tuple[str, ...]
    cycle_length_days: float | None


def menstrual_periods(
    samples: Mapping[str, MenstrualFlowRecord],
) -> list[MenstrualPeriod]:
    """Group flow samples into periods and attach completed cycle lengths."""
    ordered = sorted(samples.values(), key=lambda item: item.start)
    use_cycle_start = any(sample.cycle_start for sample in ordered)
    groups: list[list[MenstrualFlowRecord]] = []
    for sample in ordered:
        if not groups:
            groups.append([sample])
            continue
        previous = groups[-1][-1]
        if use_cycle_start:
            new_period = sample.cycle_start
        else:
            new_period = sample.start - previous.end > timedelta(days=1)
        if new_period:
            groups.append([sample])
            continue
        groups[-1].append(sample)

    periods: list[MenstrualPeriod] = []
    for index, group in enumerate(groups):
        cycle_length = None
        if index + 1 < len(groups):
            cycle_length = float((groups[index + 1][0].start.date() - group[0].start.date()).days)
        periods.append(
            MenstrualPeriod(
                start=group[0].start,
                end=max(sample.end for sample in group),
                flows=tuple(dict.fromkeys(sample.flow for sample in group)),
                cycle_length_days=cycle_length,
            )
        )
    return periods
