# File: test_sexual_activity_duration.py
# Description: Tests Sexual Activity duration in minutes from sample start and end.

"""Sexual Activity duration tests."""

from __future__ import annotations

from datetime import UTC, datetime

from custom_components.apple_health_exporter_for_ha.sexual_activity_duration import (
    sexual_activity_duration,
)
from custom_components.apple_health_exporter_for_ha.sync_models import SexualActivityRecord


def test_sexual_activity_duration_uses_sample_window() -> None:
    """A sample with a real end time reports that duration in minutes."""
    sample = SexualActivityRecord(
        uuid="sa-1",
        start=datetime(2026, 12, 22, 22, 15, tzinfo=UTC),
        end=datetime(2026, 12, 22, 22, 40, tzinfo=UTC),
        protection_used=None,
    )
    assert sexual_activity_duration(sample) == 25.0


def test_sexual_activity_duration_is_unknown_for_instant_samples() -> None:
    """Health samples with the same start and end have no recorded duration."""
    start = datetime(2026, 12, 20, 21, 0, tzinfo=UTC)
    sample = SexualActivityRecord(
        uuid="sa-2",
        start=start,
        end=start,
        protection_used=True,
    )
    assert sexual_activity_duration(sample) is None
