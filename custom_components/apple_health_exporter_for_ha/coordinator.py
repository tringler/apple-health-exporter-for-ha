"""Runtime coordinator for Apple Health webhook data."""

from __future__ import annotations

from collections.abc import Callable
from datetime import datetime, timedelta
import logging
from typing import Any

from homeassistant.config_entries import ConfigEntry
from homeassistant.core import CALLBACK_TYPE, HomeAssistant, callback
from homeassistant.helpers import device_registry as dr
from homeassistant.helpers import issue_registry as ir
from homeassistant.helpers.event import async_track_time_interval
from homeassistant.helpers.storage import Store
from homeassistant.util import dt as dt_util

from .authenticate_webhook import webhook_secret_matches
from .const import (
    CONF_SECRET,
    CONF_STALE_AFTER_HOURS,
    DEFAULT_STALE_AFTER_HOURS,
    DOMAIN,
    EVENT_SYNC,
    EVENT_WORKOUT,
    ISSUE_AUTH,
    ISSUE_NO_SYNC,
    ISSUE_STALE,
    MANUFACTURER,
    STORAGE_KEY_PREFIX,
    STORAGE_VERSION,
)
from .import_metric_statistics import import_metric_statistics
from .remove_legacy_iphone_device import remove_legacy_iphone_device
from .last_statistic_sum_before import last_statistic_sum_before
from .serialize_metric import serialize_metric
from .serialize_menstrual_flow import serialize_menstrual_flow
from .serialize_sexual_activity import serialize_sexual_activity
from .serialize_sleep_summary import serialize_sleep_summary
from .sync_details_store import SyncDetailsStore
from .sync_models import (
    DeviceInfoPayload,
    HistoryPoint,
    HistorySeries,
    MenstrualFlowRecord,
    MetricSample,
    SexualActivityRecord,
    SleepSummary,
    SyncedMetricSnapshot,
    SyncPayload,
    WorkoutRecord,
)

_LOGGER = logging.getLogger(__name__)

type AppleHealthConfigEntry = ConfigEntry["AppleHealthCoordinator"]


class AppleHealthCoordinator:
    """Stores the latest iPhone sync and exposes it to entities."""

    def __init__(self, hass: HomeAssistant, entry: AppleHealthConfigEntry) -> None:
        """Initialize empty runtime state for one config entry."""
        self.hass = hass
        self.entry = entry
        self.device: DeviceInfoPayload | None = None
        self.metrics: dict[str, MetricSample] = {}
        self.workouts: dict[str, WorkoutRecord] = {}
        self.sexual_activity: dict[str, SexualActivityRecord] = {}
        self.menstrual_flow: dict[str, MenstrualFlowRecord] = {}
        self.sleep: SleepSummary | None = None
        self.history: tuple[HistorySeries, ...] = ()
        self.last_sync: datetime | None = None
        self.available = True
        self.auth_failed = False
        self.pending_secret: str | None = None
        self.pending_secret_verified = False
        self._history_import_synced_at: datetime | None = None
        self._history_running_sums: dict[str, float] = {}
        self._listeners: list[Callable[[], None]] = []
        self._metric_listeners: list[Callable[[set[str]], None]] = []
        self._unsub_stale: CALLBACK_TYPE | None = None
        self._store: Store[dict[str, Any]] = Store(
            hass, STORAGE_VERSION, f"{STORAGE_KEY_PREFIX}.{entry.entry_id}"
        )
        self._sync_details: SyncDetailsStore = SyncDetailsStore(hass, entry.entry_id)
        self._logged_unavailable = False

    @property
    def last_sync_snapshots(self) -> tuple[SyncedMetricSnapshot, ...]:
        """Return the snapshots recorded for the most recent sync sessions."""
        return self._sync_details.snapshots

    async def async_load(self) -> None:
        """Restore the last persisted sync from Home Assistant storage."""
        stored = await self._store.async_load()
        await self._sync_details.async_load()
        if not stored:
            self._refresh_availability()
            self._update_issues()
            return
        self._restore(stored)
        self._refresh_availability()
        self._update_issues()

    async def async_start(self) -> None:
        """Start the stale-sync checker."""
        self._unsub_stale = async_track_time_interval(
            self.hass, self._async_check_stale, timedelta(minutes=15)
        )
        self.entry.async_on_unload(self._unsub_stale)

    async def async_shutdown(self) -> None:
        """Stop timers and persist the current snapshot."""
        if self._unsub_stale is not None:
            self._unsub_stale()
            self._unsub_stale = None
        await self._store.async_save(self._serialize())
        await self._sync_details.async_save()

    @callback
    def async_add_listener(self, listener: Callable[[], None]) -> Callable[[], None]:
        """Register an entity update listener and return the unsubscribe callback."""
        self._listeners.append(listener)

        def _remove() -> None:
            if listener in self._listeners:
                self._listeners.remove(listener)

        return _remove

    @callback
    def async_add_metric_listener(
        self, listener: Callable[[set[str]], None]
    ) -> Callable[[], None]:
        """Register a listener for newly appeared metric ids."""
        self._metric_listeners.append(listener)

        def _remove() -> None:
            if listener in self._metric_listeners:
                self._metric_listeners.remove(listener)

        return _remove

    def latest_workout(self) -> WorkoutRecord | None:
        """Return the workout with the newest end time."""
        if not self.workouts:
            return None
        return max(self.workouts.values(), key=lambda item: item.end)

    def stale_after(self) -> timedelta:
        """Return the configured stale timeout."""
        hours = self.entry.options.get(CONF_STALE_AFTER_HOURS, DEFAULT_STALE_AFTER_HOURS)
        return timedelta(hours=int(hours))

    async def async_handle_auth_failure(self) -> None:
        """Record a rejected webhook secret, raise a repair issue, and start reauth."""
        self.auth_failed = True
        self._update_issues()
        _LOGGER.warning("Apple Health webhook rejected an invalid secret")
        self.entry.async_start_reauth_if_available(self.hass)

    def set_pending_secret(self, secret: str) -> None:
        """Accept a rotated secret for the next iPhone ping."""
        self.pending_secret = secret
        self.pending_secret_verified = False

    def clear_pending_secret(self) -> None:
        """Forget a rotated secret after it was saved or the flow ended."""
        self.pending_secret = None
        self.pending_secret_verified = False

    def secret_matches(self, provided: str | None) -> bool:
        """Return True when the request uses the current or pending secret."""
        if webhook_secret_matches(provided, self.entry.data[CONF_SECRET]):
            return True
        if self.pending_secret and webhook_secret_matches(provided, self.pending_secret):
            self.pending_secret_verified = True
            return True
        return False

    async def async_apply_payload(self, payload: SyncPayload) -> None:
        """Apply a validated sync payload from the iPhone."""
        if payload.device is None or payload.synced_at is None:
            return

        await self.async_bind_device(payload.device)
        previous_ids = set(self.workouts)
        new_metric_ids = {metric.id for metric in payload.metrics} - set(self.metrics)

        # Capture previous values before overwriting so snapshots can report deltas.
        previous_metric_values: dict[str, float] = {
            metric.id: metric.value for metric in self.metrics.values()
        }
        previous_sleep = self.sleep

        self.device = payload.device
        self.last_sync = payload.synced_at
        self.auth_failed = False
        for metric in payload.metrics:
            self.metrics[metric.id] = metric
        for workout in payload.workouts:
            self.workouts[workout.uuid] = workout
        for sexual_sample in payload.sexual_activity:
            self.sexual_activity[sexual_sample.uuid] = sexual_sample
        for flow_sample in payload.menstrual_flow:
            self.menstrual_flow[flow_sample.uuid] = flow_sample
        if payload.sleep is not None:
            self.sleep = payload.sleep

        self._refresh_availability()
        self._update_issues()
        await self._store.async_save(self._serialize())

        # Record sync details (which metrics were transmitted and their deltas).
        self._record_sync_snapshots(payload, previous_metric_values, previous_sleep)

        self.history = payload.history
        if new_metric_ids:
            for listener in list(self._metric_listeners):
                listener(new_metric_ids)

        self._notify()
        self.import_available_history(payload.synced_at)
        self._fire_events(payload, previous_ids)

    def _record_sync_snapshots(
        self,
        payload: SyncPayload,
        previous_metric_values: dict[str, float],
        previous_sleep: SleepSummary | None = None,
    ) -> None:
        """Build SyncedMetricSnapshot entries from the just-applied payload.

        Every snapshot from the same payload shares the synced_at timestamp so
        the UI can group them into a single "sync session".
        """
        synced_at = payload.synced_at
        if synced_at is None:
            return

        snapshots: list[SyncedMetricSnapshot] = []

        for metric in payload.metrics:
            snapshots.append(
                SyncedMetricSnapshot(
                    id=metric.id,
                    name=metric.name,
                    previous_value=previous_metric_values.get(metric.id),
                    value=metric.value,
                    unit=metric.unit,
                    timestamp=synced_at,
                    kind="metric",
                )
            )

        for workout in payload.workouts:
            snapshots.append(
                SyncedMetricSnapshot(
                    id=workout.uuid,
                    name=workout.activity,
                    previous_value=None,
                    value=workout.duration_min,
                    unit="min",
                    timestamp=synced_at,
                    kind="workout",
                )
            )

        if payload.sleep is not None:
            sleep_entries = (
                ("sleep_core_minutes", "Core Sleep", payload.sleep.core_minutes, previous_sleep.core_minutes if previous_sleep else None),
                ("sleep_deep_minutes", "Deep Sleep", payload.sleep.deep_minutes, previous_sleep.deep_minutes if previous_sleep else None),
                ("sleep_rem_minutes", "REM Sleep", payload.sleep.rem_minutes, previous_sleep.rem_minutes if previous_sleep else None),
                ("sleep_awake_minutes", "Awake", payload.sleep.awake_minutes, previous_sleep.awake_minutes if previous_sleep else None),
            )
            for phase_id, phase_name, phase_value, prev_value in sleep_entries:
                snapshots.append(
                    SyncedMetricSnapshot(
                        id=phase_id,
                        name=phase_name,
                        previous_value=prev_value,
                        value=phase_value,
                        unit="min",
                        timestamp=synced_at,
                        kind="sleep",
                    )
                )

        for sample in payload.sexual_activity:
            duration_min = (sample.end - sample.start).total_seconds() / 60.0
            snapshots.append(
                SyncedMetricSnapshot(
                    id=sample.uuid,
                    name="Sexual Activity",
                    previous_value=None,
                    value=duration_min,
                    unit="min",
                    timestamp=synced_at,
                    kind="sexualActivity",
                )
            )

        flow_levels = {"light": 1.0, "medium": 2.0, "heavy": 3.0, "spotting": 0.5}
        for flow_sample in payload.menstrual_flow:
            snapshots.append(
                SyncedMetricSnapshot(
                    id=flow_sample.uuid,
                    name="Menstrual Flow",
                    previous_value=None,
                    value=flow_levels.get(flow_sample.flow, 0.0),
                    unit=flow_sample.flow,
                    timestamp=synced_at,
                    kind="menstrualFlow",
                )
            )

        self._sync_details.record(snapshots)

    async def async_clear_device(self) -> None:
        """Drop stored Health data after the user removes the device."""
        self.device = None
        self.metrics = {}
        self.workouts = {}
        self.sexual_activity = {}
        self.menstrual_flow = {}
        self.sleep = None
        self.last_sync = None
        self._sync_details.clear()
        await self._store.async_save(self._serialize())
        await self._sync_details.async_save()
        self._notify()

    async def async_bind_device(self, device: DeviceInfoPayload) -> None:
        """Attach the iPhone identity to this config entry."""
        existing = self.hass.config_entries.async_entry_for_domain_unique_id(
            DOMAIN, device.id
        )
        if existing is not None and existing.entry_id != self.entry.entry_id:
            raise ValueError("This iPhone is already configured in another entry")

        if self.entry.unique_id != device.id:
            self.hass.config_entries.async_update_entry(self.entry, unique_id=device.id)

        registry = dr.async_get(self.hass)
        registry.async_get_or_create(
            config_entry_id=self.entry.entry_id,
            identifiers={(DOMAIN, self.entry.entry_id)},
            manufacturer=MANUFACTURER,
            name=self.entry.title,
            model=device.model,
            sw_version=device.sw_version,
        )
        remove_legacy_iphone_device(self.hass, self.entry.entry_id, device.id)

    def import_available_history(self, synced_at: datetime | None = None) -> None:
        """Import stored history for metrics that already have a sensor entity."""
        if synced_at is not None and synced_at != self._history_import_synced_at:
            self._history_running_sums = {}
            self._history_import_synced_at = synced_at
        for series in self.history:
            entity_id = self._entity_id_for_metric(series.id)
            if entity_id is None:
                continue
            try:
                ending_sum = import_metric_statistics(
                    self.hass,
                    entity_id,
                    series,
                    starting_sum=self._starting_sum_for_series(series, entity_id),
                )
                self._history_running_sums[series.id] = ending_sum
            except Exception:
                _LOGGER.exception("Skipped history import for %s", series.id)
        self._import_sleep_score_history()

    def _import_sleep_score_history(self) -> None:
        """Derive and import nightly sleep_score statistics from phase history series."""
        score_entity_id = self._entity_id_for_metric("sleep_score")
        if score_entity_id is None:
            return
        by_phase: dict[str, dict[datetime, float]] = {}
        phase_ids = (
            "sleep_core_minutes",
            "sleep_deep_minutes",
            "sleep_rem_minutes",
            "sleep_awake_minutes",
        )
        for series in self.history:
            if series.id not in phase_ids:
                continue
            bucket = by_phase.setdefault(series.id, {})
            for point in series.points:
                value = point.mean if point.mean is not None else point.state
                if value is not None:
                    bucket[point.start] = value
        nights = sorted(
            {
                night
                for phase_map in by_phase.values()
                for night in phase_map
            }
        )
        if not nights:
            return

        from .sleep_score import compute_sleep_score

        points: list[HistoryPoint] = []
        for night in nights:
            core = by_phase.get("sleep_core_minutes", {}).get(night, 0.0)
            deep = by_phase.get("sleep_deep_minutes", {}).get(night, 0.0)
            rem = by_phase.get("sleep_rem_minutes", {}).get(night, 0.0)
            awake = by_phase.get("sleep_awake_minutes", {}).get(night, 0.0)
            if core + deep + rem <= 0:
                continue
            score = float(
                compute_sleep_score(
                    SleepSummary(
                        night_start=night,
                        night_end=night + timedelta(hours=24),
                        core_minutes=core,
                        deep_minutes=deep,
                        rem_minutes=rem,
                        awake_minutes=awake,
                        segments=(),
                    )
                )
            )
            points.append(
                HistoryPoint(
                    start=night,
                    state=score,
                    mean=score,
                    min=score,
                    max=score,
                )
            )
        if not points:
            return
        score_series = HistorySeries(
            id="sleep_score",
            unit="",
            aggregation="sleepLastNight",
            points=tuple(points),
        )
        try:
            import_metric_statistics(self.hass, score_entity_id, score_series)
        except Exception:
            _LOGGER.exception("Skipped history import for sleep_score")

    def _starting_sum_for_series(self, series: HistorySeries, entity_id: str) -> float:
        """Continue a chunked import, or resume from the last stored sum before a delta window."""
        if series.id in self._history_running_sums:
            return self._history_running_sums[series.id]
        if not series.points:
            return 0.0
        return last_statistic_sum_before(self.hass, entity_id, series.points[0].start)

    def _entity_id_for_metric(self, metric_id: str) -> str | None:
        """Look up the sensor entity_id created for a metric."""
        from homeassistant.helpers import entity_registry as er

        registry = er.async_get(self.hass)
        unique_id = f"{self.entry.entry_id}_{metric_id}"
        return registry.async_get_entity_id("sensor", DOMAIN, unique_id)

    def _fire_events(self, payload: SyncPayload, previous_ids: set[str]) -> None:
        """Emit bus events for a completed sync and newly seen workouts."""
        self.hass.bus.async_fire(
            EVENT_SYNC,
            {
                "entry_id": self.entry.entry_id,
                "device_id": payload.device.id if payload.device else None,
                "metric_count": len(payload.metrics),
                "workout_count": len(self.workouts),
            },
        )
        for workout in payload.workouts:
            if workout.uuid in previous_ids:
                continue
            self.hass.bus.async_fire(
                EVENT_WORKOUT,
                {
                    "entry_id": self.entry.entry_id,
                    "uuid": workout.uuid,
                    "activity": workout.activity,
                    "source": workout.source,
                    "start": workout.start.isoformat(),
                    "end": workout.end.isoformat(),
                    "duration_min": workout.duration_min,
                    "energy_kcal": workout.energy_kcal,
                },
            )

    def _refresh_availability(self) -> None:
        """Mark data unavailable when the last sync is older than the timeout."""
        if self.last_sync is None:
            self.available = True
            return
        stale = dt_util.utcnow() - self.last_sync > self.stale_after()
        was_available = self.available
        self.available = not stale
        if was_available and not self.available and not self._logged_unavailable:
            _LOGGER.info("Apple Health data is stale because the iPhone has not synced")
            self._logged_unavailable = True
        if not was_available and self.available:
            _LOGGER.info("Apple Health sync recovered")
            self._logged_unavailable = False

    async def _async_check_stale(self, _now: datetime) -> None:
        """Periodically recompute availability."""
        previous = self.available
        self._refresh_availability()
        self._update_issues()
        if previous != self.available:
            self._notify()

    def _update_issues(self) -> None:
        """Create or clear repair issues for missing, stale, or rejected syncs."""
        self._set_issue(ISSUE_NO_SYNC, self.last_sync is None, "no_sync")
        self._set_issue(
            ISSUE_STALE,
            self.last_sync is not None and not self.available,
            "stale_sync",
        )
        self._set_issue(ISSUE_AUTH, self.auth_failed, "invalid_secret")

    def _set_issue(self, issue_id: str, active: bool, translation_key: str) -> None:
        """Raise or delete one repair issue for this config entry."""
        full_id = f"{issue_id}_{self.entry.entry_id}"
        if active:
            ir.async_create_issue(
                self.hass,
                DOMAIN,
                full_id,
                config_entry_id=self.entry.entry_id,
                is_fixable=False,
                severity=ir.IssueSeverity.WARNING,
                translation_key=translation_key,
            )
            return
        ir.async_delete_issue(self.hass, DOMAIN, full_id)

    def _notify(self) -> None:
        """Tell entities to refresh their state."""
        for listener in list(self._listeners):
            listener()

    def _serialize(self) -> dict[str, Any]:
        """Convert runtime state into a JSON-serializable snapshot."""
        return {
            "device": None
            if self.device is None
            else {
                "id": self.device.id,
                "name": self.device.name,
                "model": self.device.model,
                "sw_version": self.device.sw_version,
            },
            "last_sync": None if self.last_sync is None else self.last_sync.isoformat(),
            "metrics": [serialize_metric(metric) for metric in self.metrics.values()],
            "workouts": [
                {
                    "uuid": workout.uuid,
                    "activity": workout.activity,
                    "source": workout.source,
                    "start": workout.start.isoformat(),
                    "end": workout.end.isoformat(),
                    "duration_min": workout.duration_min,
                    "energy_kcal": workout.energy_kcal,
                }
                for workout in self.workouts.values()
            ],
            "sexual_activity": [
                serialize_sexual_activity(sample)
                for sample in self.sexual_activity.values()
            ],
            "menstrual_flow": [
                serialize_menstrual_flow(sample)
                for sample in self.menstrual_flow.values()
            ],
            "sleep": None
            if self.sleep is None
            else serialize_sleep_summary(self.sleep),
        }

    def _restore(self, stored: dict[str, Any]) -> None:
        """Load a previously saved snapshot."""
        from .parse_sync_payload import parse_sync_payload

        payload = parse_sync_payload(
            {
                "schema_version": 1,
                "kind": "sync",
                "device": stored.get("device")
                or {"id": "unknown", "name": "iPhone", "model": "iPhone", "sw_version": "unknown"},
                "synced_at": stored.get("last_sync") or dt_util.utcnow().isoformat(),
                "metrics": stored.get("metrics") or [],
                "workouts": stored.get("workouts") or [],
                "history": [],
                "sexual_activity": stored.get("sexual_activity") or [],
                "menstrual_flow": stored.get("menstrual_flow") or [],
                "sleep": stored.get("sleep"),
            }
        )
        if stored.get("device"):
            self.device = payload.device
        if stored.get("last_sync"):
            self.last_sync = payload.synced_at
        self.metrics = {metric.id: metric for metric in payload.metrics}
        self.workouts = {workout.uuid: workout for workout in payload.workouts}
        self.sexual_activity = {
            sample.uuid: sample for sample in payload.sexual_activity
        }
        self.menstrual_flow = {
            sample.uuid: sample for sample in payload.menstrual_flow
        }
        self.sleep = payload.sleep
