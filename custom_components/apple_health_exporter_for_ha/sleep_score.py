"""Compute a 0–100 sleep score from the last-night sleep summary."""

from __future__ import annotations

from .sync_models import SleepSummary

# Optimal sleep duration range (minutes).
_OPTIMAL_TOTAL_LOW = 7.0 * 60  # 420 min = 7 h
_OPTIMAL_TOTAL_HIGH = 9.0 * 60  # 540 min = 9 h

# Optimal phase proportions (fraction of total sleep time, excluding awake).
_OPTIMAL_DEEP_LOW = 0.15
_OPTIMAL_DEEP_HIGH = 0.25
_OPTIMAL_REM_LOW = 0.20
_OPTIMAL_REM_HIGH = 0.25

# Weight each component contributes to the final 0–100 score.
_WEIGHT_DURATION = 40.0
_WEIGHT_DEEP = 20.0
_WEIGHT_REM = 20.0
_WEIGHT_CONTINUITY = 20.0


def compute_sleep_score(summary: SleepSummary) -> int:
    """Return a sleep score from 0 to 100.

    The score combines four components:
    - Duration: how close total sleep is to the 7–9 h optimal range.
    - Deep sleep: fraction of total sleep in the 15–25 % optimal band.
    - REM sleep: fraction of total sleep in the 20–25 % optimal band.
    - Continuity: how little awake time occurred relative to total sleep.
    """
    total_sleep = summary.core_minutes + summary.deep_minutes + summary.rem_minutes
    if total_sleep <= 0:
        return 0

    duration_score = _score_duration(total_sleep)
    deep_score = _score_proportion(
        summary.deep_minutes / total_sleep,
        _OPTIMAL_DEEP_LOW,
        _OPTIMAL_DEEP_HIGH,
    )
    rem_score = _score_proportion(
        summary.rem_minutes / total_sleep,
        _OPTIMAL_REM_LOW,
        _OPTIMAL_REM_HIGH,
    )
    continuity_score = _score_continuity(summary.awake_minutes, total_sleep)

    raw = (
        duration_score * _WEIGHT_DURATION
        + deep_score * _WEIGHT_DEEP
        + rem_score * _WEIGHT_REM
        + continuity_score * _WEIGHT_CONTINUITY
    )
    return max(0, min(100, round(raw)))


def _score_duration(total_minutes: float) -> float:
    """Return 1.0 for 7–9 h, declining outside that range."""
    if _OPTIMAL_TOTAL_LOW <= total_minutes <= _OPTIMAL_TOTAL_HIGH:
        return 1.0
    if total_minutes < _OPTIMAL_TOTAL_LOW:
        deficit = _OPTIMAL_TOTAL_LOW - total_minutes
        return max(0.0, 1.0 - deficit / _OPTIMAL_TOTAL_LOW)
    excess = total_minutes - _OPTIMAL_TOTAL_HIGH
    return max(0.0, 1.0 - excess / (3.0 * 60))


def _score_proportion(fraction: float, low: float, high: float) -> float:
    """Return 1.0 when the fraction is in [low, high], declining outside."""
    if low <= fraction <= high:
        return 1.0
    if fraction < low:
        return max(0.0, fraction / low) if low > 0 else 0.0
    over = fraction - high
    return max(0.0, 1.0 - over / max(high, 0.01))


def _score_continuity(awake_minutes: float, total_sleep: float) -> float:
    """Return 1.0 for zero awake time, declining as awake fraction grows."""
    if total_sleep <= 0:
        return 0.0
    awake_fraction = awake_minutes / (total_sleep + awake_minutes)
    if awake_fraction <= 0.02:
        return 1.0
    if awake_fraction >= 0.20:
        return 0.0
    return 1.0 - (awake_fraction - 0.02) / 0.18
