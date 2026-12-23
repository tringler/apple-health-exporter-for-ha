# File: test_activity_rings_state.py
# Description: Tests the readable Activity Rings sensor state built from ring progress.

"""Activity Rings display tests."""

from __future__ import annotations

from datetime import UTC, datetime

from custom_components.apple_health_exporter_for_ha.activity_rings_state import activity_rings_state
from custom_components.apple_health_exporter_for_ha.sync_models import MetricSample


def _rings_sample(attributes: dict[str, float | str]) -> MetricSample:
    """Return an Activity Rings sample with the given attributes."""
    return MetricSample(
        id="activitySummary",
        name="Activity Rings",
        value=0.0,
        unit="count",
        aggregation="activitySummary",
        measured_at=datetime.now(UTC),
        attributes=attributes,
    )


def test_activity_rings_state_shows_progress_against_goals() -> None:
    """The sensor state shows Move, Exercise, and Stand progress with goals."""
    sample = _rings_sample(
        {
            "move": 240.0,
            "move_goal": 500.0,
            "move_unit": "kcal",
            "exercise": 4.0,
            "exercise_goal": 30.0,
            "stand": 8.0,
            "stand_goal": 12.0,
            "closed_rings": 0.0,
        }
    )
    assert activity_rings_state(sample) == "240/500 kcal, 4/30 min, 8/12 h"


def test_activity_rings_state_uses_move_time_unit() -> None:
    """Move Time mode shows the Move ring in minutes."""
    sample = _rings_sample(
        {
            "move": 12.5,
            "move_goal": 30.0,
            "move_unit": "min",
            "exercise": 4.0,
            "exercise_goal": 30.0,
            "stand": 8.0,
            "stand_goal": 12.0,
        }
    )
    assert activity_rings_state(sample) == "12.5/30 min, 4/30 min, 8/12 h"


def test_activity_rings_state_falls_back_to_closed_count() -> None:
    """Older payloads without ring attributes keep the closed-ring count."""
    sample = MetricSample(
        id="activitySummary",
        name="Activity Rings",
        value=0.0,
        unit="count",
        aggregation="activitySummary",
        measured_at=None,
    )
    assert activity_rings_state(sample) == 0.0
