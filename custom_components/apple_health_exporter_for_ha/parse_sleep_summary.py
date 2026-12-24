"""Parse one sleep summary from the webhook payload."""

from __future__ import annotations

from typing import Any

from .sync_models import SleepSegment, SleepSummary


def parse_sleep_summary(value: Any) -> SleepSummary:
    """Return a trusted sleep summary from a raw webhook object.

    Raises PayloadError when the object is missing required fields or has wrong types.
    """
    from .parse_sync_payload import PayloadError, _parse_datetime, _require_float, _require_str

    if not isinstance(value, dict):
        raise PayloadError("sleep must be an object")

    night_start = _parse_datetime(value.get("night_start"), "sleep.night_start")
    night_end = _parse_datetime(value.get("night_end"), "sleep.night_end")

    core_minutes = _require_float(value.get("core_minutes"), "sleep.core_minutes")
    deep_minutes = _require_float(value.get("deep_minutes"), "sleep.deep_minutes")
    rem_minutes = _require_float(value.get("rem_minutes"), "sleep.rem_minutes")
    awake_minutes = _require_float(value.get("awake_minutes"), "sleep.awake_minutes")

    raw_segments = value.get("segments")
    if raw_segments is None:
        segments: tuple[SleepSegment, ...] = ()
    elif isinstance(raw_segments, list):
        segments = tuple(_parse_sleep_segment(item) for item in raw_segments)
    else:
        raise PayloadError("sleep.segments must be a list")

    return SleepSummary(
        night_start=night_start,
        night_end=night_end,
        core_minutes=core_minutes,
        deep_minutes=deep_minutes,
        rem_minutes=rem_minutes,
        awake_minutes=awake_minutes,
        segments=segments,
    )


def _parse_sleep_segment(value: Any) -> SleepSegment:
    """Return one trusted sleep segment from a raw webhook object."""
    from .parse_sync_payload import PayloadError, _parse_datetime, _require_str

    if not isinstance(value, dict):
        raise PayloadError("sleep segment must be an object")

    start = _parse_datetime(value.get("start"), "sleep.segment.start")
    end = _parse_datetime(value.get("end"), "sleep.segment.end")
    phase = _require_str(value.get("phase"), "sleep.segment.phase")

    valid_phases = {"core", "deep", "rem", "awake"}
    if phase not in valid_phases:
        raise PayloadError(f"sleep.segment.phase must be one of {valid_phases}")

    return SleepSegment(start=start, end=end, phase=phase)
