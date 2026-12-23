"""Parse one menstrual flow sample."""

from __future__ import annotations

from typing import Any

from .sync_models import MenstrualFlowRecord

MENSTRUAL_FLOW_LABELS = frozenset({"unspecified", "none", "light", "medium", "heavy"})


def parse_menstrual_flow(value: Any) -> MenstrualFlowRecord:
    """Return one trusted menstrual flow sample."""
    from .parse_sync_payload import PayloadError, _parse_datetime, _require_str

    if not isinstance(value, dict):
        raise PayloadError("menstrual flow sample must be an object")
    flow = _require_str(value.get("flow"), "menstrual_flow.flow")
    if flow not in MENSTRUAL_FLOW_LABELS:
        raise PayloadError("menstrual_flow.flow is not a known flow label")
    cycle_start = value.get("cycle_start")
    if not isinstance(cycle_start, bool):
        raise PayloadError("menstrual_flow.cycle_start must be a boolean")
    start = _parse_datetime(value.get("start"), "menstrual_flow.start")
    end = _parse_datetime(value.get("end"), "menstrual_flow.end")
    if end < start:
        end = start
    return MenstrualFlowRecord(
        uuid=_require_str(value.get("uuid"), "menstrual_flow.uuid"),
        start=start,
        end=end,
        flow=flow,
        cycle_start=cycle_start,
    )
