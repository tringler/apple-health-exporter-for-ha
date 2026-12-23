"""Serialize one stored menstrual flow sample."""

from __future__ import annotations

from typing import Any

from .sync_models import MenstrualFlowRecord


def serialize_menstrual_flow(sample: MenstrualFlowRecord) -> dict[str, Any]:
    """Return a JSON-serializable menstrual flow snapshot."""
    return {
        "uuid": sample.uuid,
        "start": sample.start.isoformat(),
        "end": sample.end.isoformat(),
        "flow": sample.flow,
        "cycle_start": sample.cycle_start,
    }
