# File: test_activity_ring_metrics_percent.py
# Description: Tests Activity ring completion percent from summary goals and achieved values.

"""Activity ring percent-from-metrics tests."""

from __future__ import annotations

from custom_components.apple_health_exporter_for_ha.activity_ring_metrics_percent import (
    activity_ring_metrics_percent,
)
from custom_components.apple_health_exporter_for_ha.sync_models import MetricSample


def _metric(
    metric_id: str,
    value: float,
    unit: str,
    aggregation: str,
    attributes: dict[str, float | str] | None = None,
) -> MetricSample:
    """Return one stored metric, optionally with Activity Ring attributes."""
    return MetricSample(
        id=metric_id,
        name=metric_id,
        value=value,
        unit=unit,
        aggregation=aggregation,
        measured_at=None,
        attributes=attributes or {},
    )


def test_ring_percent_uses_summary_progress_and_goals() -> None:
    """Each ring percent is achieved divided by the matching goal."""
    metrics = {
        "activitySummary": _metric(
            "activitySummary",
            0.0,
            "",
            "activitySummary",
            {
                "move": 240.0,
                "move_goal": 500.0,
                "exercise": 4.0,
                "exercise_goal": 30.0,
                "stand": 8.0,
                "stand_goal": 12.0,
            },
        )
    }
    assert activity_ring_metrics_percent(metrics, "move") == 48.0
    assert activity_ring_metrics_percent(metrics, "exercise") == 13.33
    assert activity_ring_metrics_percent(metrics, "stand") == 66.67


def test_ring_percent_uses_fallback_achieved_when_goal_exists() -> None:
    """Fallback daily totals still produce a percent when the goal is known."""
    metrics = {
        "activitySummary": _metric(
            "activitySummary",
            0.0,
            "",
            "activitySummary",
            {"stand_goal": 12.0},
        ),
        "appleStandHour": _metric("appleStandHour", 9.0, "h", "categoryCountToday"),
    }
    assert activity_ring_metrics_percent(metrics, "stand") == 75.0


def test_ring_percent_stays_empty_without_goal_or_achieved() -> None:
    """Percent stays empty when the goal or achieved value is missing."""
    metrics = {
        "activitySummary": _metric("activitySummary", 0.0, "count", "activitySummary"),
        "appleStandHour": _metric("appleStandHour", 9.0, "h", "categoryCountToday"),
    }
    assert activity_ring_metrics_percent(metrics, "stand") is None
    assert activity_ring_metrics_percent(metrics, "unknown") is None
    zero_goal = {
        "activitySummary": _metric(
            "activitySummary",
            0.0,
            "",
            "activitySummary",
            {"stand": 8.0, "stand_goal": 0.0},
        )
    }
    assert activity_ring_metrics_percent(zero_goal, "stand") is None
