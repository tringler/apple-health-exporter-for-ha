"""Static Apple Health sensor keys."""

from __future__ import annotations

STATIC_SENSOR_KEYS: frozenset[str] = frozenset(
    {
        "last_workout",
        "last_workout_duration",
        "last_workout_energy",
        "workout_count",
        "last_sexual_activity",
        "last_sexual_activity_duration",
        "last_menstrual_cycle_duration",
        "last_period_start",
        "sleep_hours",
        "move_ring",
        "exercise_ring",
        "stand_ring",
        "move_ring_percent",
        "exercise_ring_percent",
        "stand_ring_percent",
        "last_sync",
    }
)
