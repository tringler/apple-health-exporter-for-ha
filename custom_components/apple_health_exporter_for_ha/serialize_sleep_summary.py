"""Serialize a stored sleep summary for persistence."""

from __future__ import annotations

from typing import Any

from .sync_models import SleepSummary


def serialize_sleep_summary(summary: SleepSummary) -> dict[str, Any]:
    """Return a JSON-serializable sleep summary snapshot."""
    return {
        "night_start": summary.night_start.isoformat(),
        "night_end": summary.night_end.isoformat(),
        "core_minutes": summary.core_minutes,
        "deep_minutes": summary.deep_minutes,
        "rem_minutes": summary.rem_minutes,
        "awake_minutes": summary.awake_minutes,
        "segments": [
            {
                "start": segment.start.isoformat(),
                "end": segment.end.isoformat(),
                "phase": segment.phase,
            }
            for segment in summary.segments
        ],
    }
