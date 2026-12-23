"""Parse one sexual activity sample."""

from __future__ import annotations

from typing import Any

from .sync_models import SexualActivityRecord


def parse_sexual_activity(value: Any) -> SexualActivityRecord:
    """Return one trusted sexual activity sample."""
    from .parse_sync_payload import PayloadError, _parse_datetime, _require_str

    if not isinstance(value, dict):
        raise PayloadError("sexual activity sample must be an object")
    protection = value.get("protection_used")
    if protection is not None and not isinstance(protection, bool):
        raise PayloadError("sexual_activity.protection_used must be a boolean")
    start = _parse_datetime(value.get("start"), "sexual_activity.start")
    end = _parse_datetime(value.get("end"), "sexual_activity.end")
    if end < start:
        end = start
    return SexualActivityRecord(
        uuid=_require_str(value.get("uuid"), "sexual_activity.uuid"),
        start=start,
        end=end,
        protection_used=protection,
    )
