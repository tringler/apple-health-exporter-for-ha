# File: test_menstrual_cycle_length.py
# Description: Tests last completed menstrual cycle length from flow samples.

"""Menstrual cycle length tests."""

from __future__ import annotations

from datetime import UTC, datetime

from custom_components.apple_health_exporter_for_ha.menstrual_cycle_length_days import (
    menstrual_cycle_length_days,
)
from custom_components.apple_health_exporter_for_ha.sync_models import MenstrualFlowRecord


def _sample(
    uuid: str,
    start: datetime,
    cycle_start: bool,
    flow: str = "medium",
) -> MenstrualFlowRecord:
    """Build one menstrual flow sample for cycle length tests."""
    return MenstrualFlowRecord(
        uuid=uuid,
        start=start,
        end=start,
        flow=flow,
        cycle_start=cycle_start,
    )


def test_menstrual_cycle_length_uses_last_two_cycle_starts() -> None:
    """The last completed cycle is the gap between the newest two cycle starts."""
    samples = {
        "a": _sample("a", datetime(2026, 10, 1, 8, 0, tzinfo=UTC), True),
        "b": _sample("b", datetime(2026, 10, 3, 8, 0, tzinfo=UTC), False),
        "c": _sample("c", datetime(2026, 10, 29, 8, 0, tzinfo=UTC), True),
    }
    assert menstrual_cycle_length_days(samples) == 28.0


def test_menstrual_cycle_length_is_unknown_with_one_cycle() -> None:
    """A single cycle start cannot produce a completed cycle length."""
    samples = {
        "a": _sample("a", datetime(2026, 10, 1, 8, 0, tzinfo=UTC), True),
    }
    assert menstrual_cycle_length_days(samples) is None
