"""Serialize one stored sexual activity sample."""

from __future__ import annotations

from typing import Any

from .sync_models import SexualActivityRecord


def serialize_sexual_activity(sample: SexualActivityRecord) -> dict[str, Any]:
    """Return a JSON-serializable sexual activity snapshot."""
    serialized: dict[str, Any] = {
        "uuid": sample.uuid,
        "start": sample.start.isoformat(),
        "end": sample.end.isoformat(),
    }
    if sample.protection_used is not None:
        serialized["protection_used"] = sample.protection_used
    return serialized
