"""Typed models for Apple Health sync payloads."""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime


@dataclass(frozen=True, slots=True)
class DeviceInfoPayload:
    """iPhone identity sent with every sync."""

    id: str
    name: str
    model: str
    sw_version: str


@dataclass(frozen=True, slots=True)
class MetricSample:
    """One current Health reading."""

    id: str
    name: str
    value: float
    unit: str
    aggregation: str
    measured_at: datetime | None
    attributes: dict[str, float | str] = field(default_factory=dict)


@dataclass(frozen=True, slots=True)
class WorkoutRecord:
    """One Apple Health workout."""

    uuid: str
    activity: str
    source: str
    start: datetime
    end: datetime
    duration_min: float
    energy_kcal: float | None


@dataclass(frozen=True, slots=True)
class SexualActivityRecord:
    """One Apple Health sexual activity sample."""

    uuid: str
    start: datetime
    end: datetime
    protection_used: bool | None


@dataclass(frozen=True, slots=True)
class MenstrualFlowRecord:
    """One Apple Health menstrual flow sample."""

    uuid: str
    start: datetime
    end: datetime
    flow: str
    cycle_start: bool


@dataclass(frozen=True, slots=True)
class SleepSegment:
    """One sleep phase segment with a start, end, and phase label."""

    start: datetime
    end: datetime
    phase: str


@dataclass(frozen=True, slots=True)
class SleepSummary:
    """Aggregated sleep summary for the last night (18:00–18:00 boundary)."""

    night_start: datetime
    night_end: datetime
    core_minutes: float
    deep_minutes: float
    rem_minutes: float
    awake_minutes: float
    segments: tuple[SleepSegment, ...]


@dataclass(frozen=True, slots=True)
class HistoryPoint:
    """One hourly or nightly history bucket."""

    start: datetime
    state: float | None = None
    sum: float | None = None
    mean: float | None = None
    min: float | None = None
    max: float | None = None


@dataclass(frozen=True, slots=True)
class SyncedMetricSnapshot:
    """One metric (or record) that was transmitted in a single sync session.

    Captures the delta between the previous stored value and the freshly synced
    value so the UI can show what the last sync actually changed.
    """

    id: str
    name: str
    previous_value: float | None
    value: float
    unit: str
    timestamp: datetime
    kind: str  # "metric", "workout", "sexualActivity", "menstrualFlow", "sleep"


@dataclass(frozen=True, slots=True)
class HistorySeries:
    """History buckets for one Health metric."""

    id: str
    unit: str
    aggregation: str
    points: tuple[HistoryPoint, ...]


@dataclass(frozen=True, slots=True)
class SyncPayload:
    """Parsed webhook body from the iPhone app."""

    kind: str
    device: DeviceInfoPayload | None
    synced_at: datetime | None
    metrics: tuple[MetricSample, ...] = field(default_factory=tuple)
    workouts: tuple[WorkoutRecord, ...] = field(default_factory=tuple)
    history: tuple[HistorySeries, ...] = field(default_factory=tuple)
    sexual_activity: tuple[SexualActivityRecord, ...] = field(default_factory=tuple)
    menstrual_flow: tuple[MenstrualFlowRecord, ...] = field(default_factory=tuple)
    sleep: SleepSummary | None = None
