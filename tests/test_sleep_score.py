# File: test_sleep_score.py
# Description: Unit tests for the sleep score computation.

"""Sleep score tests."""

from __future__ import annotations

from datetime import UTC, datetime, timedelta

from custom_components.apple_health_exporter_for_ha.sleep_score import (
    compute_sleep_score,
)
from custom_components.apple_health_exporter_for_ha.sync_models import (
    SleepSegment,
    SleepSummary,
)


def _summary(
    core: float,
    deep: float,
    rem: float,
    awake: float = 0.0,
) -> SleepSummary:
    """Build a sleep summary with the given phase durations and no segments."""
    return SleepSummary(
        night_start=datetime(2026, 12, 23, 18, 0, tzinfo=UTC),
        night_end=datetime(2026, 12, 24, 18, 0, tzinfo=UTC),
        core_minutes=core,
        deep_minutes=deep,
        rem_minutes=rem,
        awake_minutes=awake,
        segments=(),
    )


def test_zero_sleep_returns_zero() -> None:
    """No sleep data produces a score of zero."""
    assert compute_sleep_score(_summary(0, 0, 0)) == 0


def test_optimal_sleep_scores_high() -> None:
    """Ideal duration and phase proportions yield a high score."""
    # 8h total: 240 core, 120 deep (20%), 120 rem (20%), 10 min awake.
    summary = _summary(core=240, deep=120, rem=120, awake=10)
    score = compute_sleep_score(summary)
    assert 85 <= score <= 100


def test_short_sleep_penalizes_duration() -> None:
    """Sleeping only 4 h with poor proportions reduces the score."""
    summary = _summary(core=150, deep=30, rem=30, awake=30)
    score = compute_sleep_score(summary)
    assert score < 70


def test_heavy_awake_time_reduces_score() -> None:
    """Long awake periods lower the continuity score."""
    summary = _summary(core=200, deep=100, rem=100, awake=120)
    score = compute_sleep_score(summary)
    assert score < 80


def test_no_deep_sleep_penalizes() -> None:
    """Zero deep sleep reduces the score significantly."""
    summary = _summary(core=350, deep=0, rem=130, awake=5)
    score = compute_sleep_score(summary)
    assert score < 85


def test_no_rem_sleep_penalizes() -> None:
    """Zero REM sleep reduces the score significantly."""
    summary = _summary(core=350, deep=130, rem=0, awake=5)
    score = compute_sleep_score(summary)
    assert score < 85


def test_score_is_clamped_to_0_100() -> None:
    """The score never leaves the 0–100 range."""
    worst = _summary(core=0, deep=0, rem=0, awake=600)
    best = _summary(core=240, deep=120, rem=120, awake=0)
    assert 0 <= compute_sleep_score(worst) <= 100
    assert 0 <= compute_sleep_score(best) <= 100
