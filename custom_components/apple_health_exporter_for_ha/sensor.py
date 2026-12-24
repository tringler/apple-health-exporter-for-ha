"""Sensor platform for Apple Health."""

from __future__ import annotations

from datetime import datetime
from typing import Any

from homeassistant.components.sensor import SensorEntity
from homeassistant.const import EntityCategory
from homeassistant.core import HomeAssistant, callback
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback

from .coordinator import AppleHealthConfigEntry, AppleHealthCoordinator
from .entity import AppleHealthEntity
from .metric_catalog import (
    EXERCISE_RING,
    EXERCISE_RING_PERCENT,
    LAST_SYNC,
    LAST_SYNC_DETAILS,
    LAST_WORKOUT,
    LAST_WORKOUT_DURATION,
    LAST_WORKOUT_ENERGY,
    MOVE_RING,
    MOVE_RING_PERCENT,
    SLEEP_HOURS,
    STAND_RING,
    STAND_RING_PERCENT,
    WORKOUT_COUNT,
    MetricCatalogEntry,
    METRIC_CATALOG,
    catalog_entry_for,
)
from .ring_percent_sensor import AppleHealthRingPercentSensor
from .ring_sensor import AppleHealthRingSensor
from .round_kcal_value import round_kcal_value
from .reading_uses_whole_number import reading_uses_whole_number
from .metric_native_value import metric_native_value
from .metric_sensor_options import metric_sensor_options
from .last_menstrual_cycle_duration_sensor import (
    AppleHealthLastMenstrualCycleDurationSensor,
)
from .last_period_start_sensor import AppleHealthLastPeriodStartSensor
from .last_sexual_activity_sensor import AppleHealthLastSexualActivitySensor
from .last_sexual_activity_duration_sensor import (
    AppleHealthLastSexualActivityDurationSensor,
)
from .metric_catalog_aggregation import metric_catalog_aggregation
from .metric_catalog_unit import metric_catalog_unit
from .metric_sensor_display_name import metric_sensor_display_name
from .metric_sensor_starts_enabled import metric_sensor_starts_enabled
from .selectable_metric_sensor_ids import selectable_metric_sensor_ids
from .sleep_hours import sleep_hours
from .sleep_sensors import AppleHealthSleepPhaseSensor, AppleHealthSleepScoreSensor

PARALLEL_UPDATES = 0


async def async_setup_entry(
    hass: HomeAssistant,
    entry: AppleHealthConfigEntry,
    async_add_entities: AddConfigEntryEntitiesCallback,
) -> None:
    """Set up Apple Health sensors for the catalog and later unknown metrics."""
    coordinator = entry.runtime_data
    known: set[str] = set()

    @callback
    def _add_metric_entities(metric_ids: set[str]) -> None:
        """Create sensors for metric ids that do not have an entity yet."""
        new_ids = {
            metric_id
            for metric_id in metric_ids - known
            if metric_id not in {"sexualActivity", "menstrualFlow"}
        }
        known.update(metric_ids)
        if not new_ids:
            return
        async_add_entities(
            AppleHealthMetricSensor(coordinator, metric_id) for metric_id in sorted(new_ids)
        )

    entities: list[SensorEntity] = [
        AppleHealthStaticSensor(coordinator, "last_workout", LAST_WORKOUT),
        AppleHealthStaticSensor(coordinator, "last_workout_duration", LAST_WORKOUT_DURATION),
        AppleHealthStaticSensor(coordinator, "last_workout_energy", LAST_WORKOUT_ENERGY),
        AppleHealthStaticSensor(coordinator, "workout_count", WORKOUT_COUNT),
        AppleHealthLastSexualActivitySensor(coordinator),
        AppleHealthLastSexualActivityDurationSensor(coordinator),
        AppleHealthLastMenstrualCycleDurationSensor(coordinator),
        AppleHealthLastPeriodStartSensor(coordinator),
        AppleHealthStaticSensor(coordinator, "sleep_hours", SLEEP_HOURS),
        AppleHealthSleepPhaseSensor(coordinator, "sleep_core_minutes"),
        AppleHealthSleepPhaseSensor(coordinator, "sleep_deep_minutes"),
        AppleHealthSleepPhaseSensor(coordinator, "sleep_rem_minutes"),
        AppleHealthSleepPhaseSensor(coordinator, "sleep_awake_minutes"),
        AppleHealthSleepScoreSensor(coordinator),
        AppleHealthRingSensor(coordinator, "move_ring", MOVE_RING),
        AppleHealthRingSensor(coordinator, "exercise_ring", EXERCISE_RING),
        AppleHealthRingSensor(coordinator, "stand_ring", STAND_RING),
        AppleHealthRingPercentSensor(coordinator, "move_ring_percent", MOVE_RING_PERCENT),
        AppleHealthRingPercentSensor(
            coordinator, "exercise_ring_percent", EXERCISE_RING_PERCENT
        ),
        AppleHealthRingPercentSensor(
            coordinator, "stand_ring_percent", STAND_RING_PERCENT
        ),
        AppleHealthStaticSensor(
            coordinator, "last_sync", LAST_SYNC, entity_category=EntityCategory.DIAGNOSTIC
        ),
        AppleHealthLastSyncDetailsSensor(coordinator),
    ]
    async_add_entities(entities)
    _add_metric_entities(set(coordinator.metrics) | selectable_metric_sensor_ids())
    entry.async_on_unload(coordinator.async_add_metric_listener(_add_metric_entities))


class AppleHealthMetricSensor(AppleHealthEntity, SensorEntity):
    """Sensor for one current Apple Health metric."""

    def __init__(self, coordinator: AppleHealthCoordinator, metric_id: str) -> None:
        """Create a metric sensor from the catalog."""
        super().__init__(coordinator, metric_id)
        sample = coordinator.metrics.get(metric_id)
        aggregation = (
            sample.aggregation
            if sample is not None
            else metric_catalog_aggregation(metric_id)
        )
        unit = sample.unit if sample is not None else metric_catalog_unit(metric_id)
        self._catalog = catalog_entry_for(metric_id, aggregation, unit)
        if metric_id in METRIC_CATALOG:
            self._attr_translation_key = self._catalog.translation_key
        else:
            self._attr_translation_key = "health_metric"
            self._attr_translation_placeholders = {
                "name": metric_sensor_display_name(
                    metric_id, sample.name if sample is not None else None
                )
            }
        self._attr_device_class = self._catalog.device_class
        self._attr_state_class = self._catalog.state_class
        self._attr_native_unit_of_measurement = self._catalog.unit
        self._attr_entity_registry_enabled_default = metric_sensor_starts_enabled(
            coordinator.entry, metric_id, sample is not None
        )
        options = metric_sensor_options(metric_id)
        if options is not None:
            self._attr_options = options
        if reading_uses_whole_number(metric_id, self._catalog.unit):
            self._attr_suggested_display_precision = 0

    @property
    def native_value(self) -> str | float | None:
        """Return the latest synced value for this metric."""
        sample = self.coordinator.metrics.get(self._key)
        if sample is None:
            return None
        return metric_native_value(sample)

    @property
    def extra_state_attributes(self) -> dict[str, str | float]:
        """Return the Health type, aggregation, and optional metric details."""
        sample = self.coordinator.metrics.get(self._key)
        if sample is None:
            return {}
        attributes: dict[str, str | float] = {
            "health_type": sample.id,
            "aggregation": sample.aggregation,
        }
        if sample.measured_at is not None:
            attributes["measured_at"] = sample.measured_at.isoformat()
        attributes.update(sample.attributes)
        if sample.id == "sleep":
            attributes["hours"] = sleep_hours(sample.value)
        return attributes


class AppleHealthStaticSensor(AppleHealthEntity, SensorEntity):
    """Sensor derived from workouts or sync metadata."""

    def __init__(
        self,
        coordinator: AppleHealthCoordinator,
        key: str,
        catalog: MetricCatalogEntry,
        entity_category: EntityCategory | None = None,
    ) -> None:
        """Create a derived sensor."""
        super().__init__(coordinator, key)
        self._catalog = catalog
        self._attr_translation_key = catalog.translation_key
        self._attr_device_class = catalog.device_class
        self._attr_state_class = catalog.state_class
        self._attr_native_unit_of_measurement = catalog.unit
        self._attr_entity_category = entity_category
        if reading_uses_whole_number(key, catalog.unit):
            self._attr_suggested_display_precision = 0

    @property
    def native_value(self) -> str | float | datetime | None:
        """Return the derived sensor value."""
        workout = self.coordinator.latest_workout()
        if self._key == "last_sync":
            return self.coordinator.last_sync
        if self._key == "workout_count":
            return len(self.coordinator.workouts)
        if self._key == "sleep_hours":
            sleep = self.coordinator.metrics.get("sleep")
            if sleep is None:
                return None
            return sleep_hours(sleep.value)
        if workout is None:
            return None
        if self._key == "last_workout":
            return workout.source
        if self._key == "last_workout_duration":
            return workout.duration_min
        if self._key == "last_workout_energy":
            if workout.energy_kcal is None:
                return None
            return round_kcal_value(workout.energy_kcal)
        return None

    @property
    def extra_state_attributes(self) -> dict[str, Any]:
        """Return last-workout details for workout sensors."""
        if self._key == "sleep_hours":
            sleep = self.coordinator.metrics.get("sleep")
            if sleep is None:
                return {}
            return {"minutes": sleep.value}
        if self._key == "last_sync":
            return _last_sync_attributes(self.coordinator)
        workout = self.coordinator.latest_workout()
        if workout is None or self._key == "last_sync":
            return {}
        attributes: dict[str, Any] = {
            "activity": workout.activity,
            "source": workout.source,
            "start": workout.start.isoformat(),
            "end": workout.end.isoformat(),
            "duration_min": workout.duration_min,
            "workout_uuid": workout.uuid,
        }
        if workout.energy_kcal is not None:
            attributes["energy_kcal"] = round_kcal_value(workout.energy_kcal)
        return attributes


class AppleHealthLastSyncDetailsSensor(AppleHealthEntity, SensorEntity):
    """Sensor that reports the count and details of the last sync session."""

    _attr_translation_key = "last_sync_details"
    _attr_entity_category = EntityCategory.DIAGNOSTIC
    _attr_icon = "mdi:clipboard-list-outline"

    def __init__(self, coordinator: AppleHealthCoordinator) -> None:
        """Bind the sensor to the coordinator."""
        super().__init__(coordinator, "last_sync_details")

    @property
    def native_value(self) -> int:
        """Return how many snapshots were recorded in the most recent sync."""
        snapshots = self.coordinator.last_sync_snapshots
        if not snapshots:
            return 0
        # The most recent sync is at the front; count entries with that timestamp.
        newest = snapshots[0].timestamp
        return sum(1 for snapshot in snapshots if snapshot.timestamp == newest)

    @property
    def extra_state_attributes(self) -> dict[str, Any]:
        """Return the full list of snapshots from the last sync session."""
        snapshots = self.coordinator.last_sync_snapshots
        if not snapshots:
            return {"synced_metrics": []}
        newest = snapshots[0].timestamp
        last_sync_entries = [
            _snapshot_to_dict(snapshot)
            for snapshot in snapshots
            if snapshot.timestamp == newest
        ]
        return {
            "last_sync_session": newest.isoformat(),
            "metric_count": sum(1 for entry in last_sync_entries if entry["kind"] == "metric"),
            "workout_count": sum(1 for entry in last_sync_entries if entry["kind"] == "workout"),
            "sleep_recorded": any(entry["kind"] == "sleep" for entry in last_sync_entries),
            "synced_metrics": last_sync_entries,
        }


def _last_sync_attributes(coordinator: AppleHealthCoordinator) -> dict[str, Any]:
    """Build extra attributes for the last_sync sensor from the snapshot store."""
    snapshots = coordinator.last_sync_snapshots
    if not snapshots:
        return {}
    newest = snapshots[0].timestamp
    last_sync_entries = [
        _snapshot_to_dict(snapshot)
        for snapshot in snapshots
        if snapshot.timestamp == newest
    ]
    return {
        "synced_metric_count": len(last_sync_entries),
        "synced_metrics": last_sync_entries,
    }


def _snapshot_to_dict(snapshot: object) -> dict[str, Any]:
    """Serialize a SyncedMetricSnapshot for attribute display."""
    from .sync_models import SyncedMetricSnapshot

    if not isinstance(snapshot, SyncedMetricSnapshot):
        return {}
    result: dict[str, Any] = {
        "id": snapshot.id,
        "name": snapshot.name,
        "value": snapshot.value,
        "unit": snapshot.unit,
        "timestamp": snapshot.timestamp.isoformat(),
        "kind": snapshot.kind,
    }
    if snapshot.previous_value is not None:
        result["previous_value"] = snapshot.previous_value
    return result
