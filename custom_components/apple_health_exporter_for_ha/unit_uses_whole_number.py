"""Detect units that Home Assistant should store as whole numbers."""

from __future__ import annotations

_WHOLE_NUMBER_UNITS = frozenset(
    {
        "ECGs",
        "W",
        "audiograms",
        "bpm",
        "breaths/min",
        "d",
        "dB",
        "documents",
        "doses",
        "drinks",
        "entries",
        "events",
        "falls",
        "floors",
        "index",
        "kcal",
        "mL",
        "medications",
        "mg/dL",
        "min",
        "ml",
        "mmHg",
        "ms",
        "points",
        "prescriptions",
        "puffs",
        "pushes",
        "readings",
        "records",
        "routes",
        "rpm",
        "score",
        "series",
        "steps",
        "strokes",
        "workouts",
        "years",
    }
)


def unit_uses_whole_number(unit: str | None) -> bool:
    """Return True when the unit is stored and shown without decimal places."""
    return unit in _WHOLE_NUMBER_UNITS
