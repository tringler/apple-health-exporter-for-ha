"""Parse Apple Health webhook payloads."""

from __future__ import annotations

from datetime import datetime
from typing import Any

from homeassistant.util import dt as dt_util

from .const import KIND_PING, KIND_SYNC, SCHEMA_VERSION
from .parse_menstrual_flow import parse_menstrual_flow
from .parse_metric_attributes import parse_metric_attributes
from .parse_sexual_activity import parse_sexual_activity
from .parse_sleep_summary import parse_sleep_summary
from .round_activity_ring_attributes import round_activity_ring_attributes
from .round_health_reading import round_health_reading
from .round_kcal_value import round_kcal_value
from .sync_models import (
    DeviceInfoPayload,
    HistoryPoint,
    HistorySeries,
    MetricSample,
    SyncPayload,
    WorkoutRecord,
)


class PayloadError(ValueError):
    """Raised when a webhook body is not a valid Apple Health payload."""


def parse_sync_payload(raw: Any) -> SyncPayload:
    """Parse a webhook JSON object into a trusted SyncPayload.

    Raises PayloadError when the body is missing required fields or has the wrong types.
    """
    if not isinstance(raw, dict):
        raise PayloadError("Payload must be a JSON object")

    version = raw.get("schema_version")
    if version != SCHEMA_VERSION:
        raise PayloadError("Unsupported schema_version")

    kind = raw.get("kind")
    if kind not in {KIND_PING, KIND_SYNC}:
        raise PayloadError("kind must be ping or sync")

    if kind == KIND_PING:
        device = _parse_device(raw.get("device")) if raw.get("device") is not None else None
        return SyncPayload(kind=KIND_PING, device=device, synced_at=None)

    device = _parse_device(raw.get("device"))
    synced_at = _parse_datetime(raw.get("synced_at"), "synced_at")
    metrics = tuple(_parse_metric(item) for item in _require_list(raw.get("metrics"), "metrics"))
    workouts = tuple(
        _parse_workout(item) for item in _require_list(raw.get("workouts"), "workouts")
    )
    history = tuple(
        _parse_history(item) for item in _require_list(raw.get("history"), "history")
    )
    sexual_activity = tuple(
        parse_sexual_activity(item)
        for item in _require_list(raw.get("sexual_activity"), "sexual_activity")
    )
    menstrual_flow = tuple(
        parse_menstrual_flow(item)
        for item in _require_list(raw.get("menstrual_flow"), "menstrual_flow")
    )
    raw_sleep = raw.get("sleep")
    sleep = parse_sleep_summary(raw_sleep) if raw_sleep is not None else None
    return SyncPayload(
        kind=KIND_SYNC,
        device=device,
        synced_at=synced_at,
        metrics=metrics,
        workouts=workouts,
        history=history,
        sexual_activity=sexual_activity,
        menstrual_flow=menstrual_flow,
        sleep=sleep,
    )


def _require_list(value: Any, field: str) -> list[Any]:
    """Return a list field or raise when the type is wrong."""
    if value is None:
        return []
    if not isinstance(value, list):
        raise PayloadError(f"{field} must be a list")
    return value


def _parse_device(value: Any) -> DeviceInfoPayload:
    """Parse the device object from a sync payload."""
    if not isinstance(value, dict):
        raise PayloadError("device must be an object")
    device_id = _require_str(value.get("id"), "device.id")
    name = _optional_str(value.get("name"), "").strip()
    model = _optional_str(value.get("model"), "iPhone")
    sw_version = _optional_str(value.get("sw_version"), "unknown")
    return DeviceInfoPayload(id=device_id, name=name, model=model, sw_version=sw_version)


def _parse_metric(value: Any) -> MetricSample:
    """Parse one current metric reading."""
    if not isinstance(value, dict):
        raise PayloadError("metric must be an object")
    measured_at = value.get("measured_at")
    unit = _optional_str(value.get("unit"), "")
    metric_id = _require_str(value.get("id"), "metric.id")
    return MetricSample(
        id=metric_id,
        name=_require_str(value.get("name"), "metric.name"),
        value=round_health_reading(
            _require_float(value.get("value"), "metric.value"), unit, metric_id
        ),
        unit=unit,
        aggregation=_require_str(value.get("aggregation"), "metric.aggregation"),
        measured_at=_parse_datetime(measured_at, "metric.measured_at")
        if measured_at is not None
        else None,
        attributes=round_activity_ring_attributes(
            parse_metric_attributes(value.get("attributes"))
        ),
    )


def _parse_workout(value: Any) -> WorkoutRecord:
    """Parse one workout record."""
    if not isinstance(value, dict):
        raise PayloadError("workout must be an object")
    energy = value.get("energy_kcal")
    return WorkoutRecord(
        uuid=_require_str(value.get("uuid"), "workout.uuid"),
        activity=_require_str(value.get("activity"), "workout.activity"),
        source=_require_str(value.get("source"), "workout.source"),
        start=_parse_datetime(value.get("start"), "workout.start"),
        end=_parse_datetime(value.get("end"), "workout.end"),
        duration_min=round_health_reading(
            _require_float(value.get("duration_min"), "workout.duration_min"), "min"
        ),
        energy_kcal=None
        if energy is None
        else round_kcal_value(_require_float(energy, "workout.energy_kcal")),
    )


def _parse_history(value: Any) -> HistorySeries:
    """Parse one history series."""
    if not isinstance(value, dict):
        raise PayloadError("history item must be an object")
    unit = _optional_str(value.get("unit"), "")
    metric_id = _require_str(value.get("id"), "history.id")
    points = tuple(
        _parse_history_point(item, unit, metric_id)
        for item in _require_list(value.get("points"), "history.points")
    )
    return HistorySeries(
        id=metric_id,
        unit=unit,
        aggregation=_require_str(value.get("aggregation"), "history.aggregation"),
        points=points,
    )


def _parse_history_point(value: Any, unit: str, metric_id: str) -> HistoryPoint:
    """Parse one history bucket."""
    if not isinstance(value, dict):
        raise PayloadError("history point must be an object")
    return HistoryPoint(
        start=_parse_datetime(value.get("start"), "history.point.start"),
        state=_optional_reading(value.get("state"), "history.point.state", unit, metric_id),
        sum=_optional_reading(value.get("sum"), "history.point.sum", unit, metric_id),
        mean=_optional_reading(value.get("mean"), "history.point.mean", unit, metric_id),
        min=_optional_reading(value.get("min"), "history.point.min", unit, metric_id),
        max=_optional_reading(value.get("max"), "history.point.max", unit, metric_id),
    )


def _parse_datetime(value: Any, field: str) -> datetime:
    """Parse an ISO-8601 timestamp into an aware datetime."""
    if not isinstance(value, str) or not value:
        raise PayloadError(f"{field} must be an ISO-8601 string")
    parsed = dt_util.parse_datetime(value)
    if parsed is None:
        raise PayloadError(f"{field} is not a valid timestamp")
    if parsed.tzinfo is None:
        return parsed.replace(tzinfo=dt_util.UTC)
    return parsed


def _require_str(value: Any, field: str) -> str:
    """Return a non-empty string field."""
    if not isinstance(value, str) or not value.strip():
        raise PayloadError(f"{field} must be a non-empty string")
    return value.strip()


def _optional_str(value: Any, default: str) -> str:
    """Return a string field or the default when omitted."""
    if value is None:
        return default
    if not isinstance(value, str):
        raise PayloadError("optional string field has the wrong type")
    return value


def _require_float(value: Any, field: str) -> float:
    """Return a numeric field as float."""
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise PayloadError(f"{field} must be a number")
    return float(value)


def _optional_reading(
    value: Any, field: str, unit: str, metric_id: str
) -> float | None:
    """Return an optional history reading rounded for its unit."""
    if value is None:
        return None
    return round_health_reading(_require_float(value, field), unit, metric_id)
