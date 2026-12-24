"""Sleep phase duration and sleep score sensors."""

from __future__ import annotations

from homeassistant.components.sensor import SensorEntity

from .coordinator import AppleHealthCoordinator
from .entity import AppleHealthEntity
from .metric_catalog import (
    SLEEP_AWAKE_MINUTES,
    SLEEP_CORE_MINUTES,
    SLEEP_DEEP_MINUTES,
    SLEEP_REM_MINUTES,
    SLEEP_SCORE,
    MetricCatalogEntry,
)
from .sleep_score import compute_sleep_score

_PHASE_KEY = {
    "sleep_core_minutes": "core_minutes",
    "sleep_deep_minutes": "deep_minutes",
    "sleep_rem_minutes": "rem_minutes",
    "sleep_awake_minutes": "awake_minutes",
}
_PHASE_CATALOG = {
    "sleep_core_minutes": SLEEP_CORE_MINUTES,
    "sleep_deep_minutes": SLEEP_DEEP_MINUTES,
    "sleep_rem_minutes": SLEEP_REM_MINUTES,
    "sleep_awake_minutes": SLEEP_AWAKE_MINUTES,
}


class AppleHealthSleepPhaseSensor(AppleHealthEntity, SensorEntity):
    """Sensor for one sleep phase duration (core, deep, rem, or awake minutes)."""

    def __init__(self, coordinator: AppleHealthCoordinator, key: str) -> None:
        """Create a sleep phase sensor."""
        super().__init__(coordinator, key)
        catalog = _PHASE_CATALOG[key]
        self._attr_translation_key = catalog.translation_key
        self._attr_device_class = catalog.device_class
        self._attr_state_class = catalog.state_class
        self._attr_native_unit_of_measurement = catalog.unit
        self._attr_entity_registry_enabled_default = False

    @property
    def native_value(self) -> float | None:
        """Return the duration in minutes for this sleep phase."""
        summary = self.coordinator.sleep
        if summary is None:
            return None
        attribute = _PHASE_KEY[self._key]
        value = getattr(summary, attribute)
        return value if value > 0 else None

    @property
    def extra_state_attributes(self) -> dict[str, float | str]:
        """Return the night boundaries for context."""
        summary = self.coordinator.sleep
        if summary is None:
            return {}
        return {
            "night_start": summary.night_start.isoformat(),
            "night_end": summary.night_end.isoformat(),
        }


class AppleHealthSleepScoreSensor(AppleHealthEntity, SensorEntity):
    """Sensor that computes a 0–100 sleep score from the last night."""

    def __init__(self, coordinator: AppleHealthCoordinator) -> None:
        """Create the sleep score sensor."""
        super().__init__(coordinator, "sleep_score")
        self._attr_translation_key = SLEEP_SCORE.translation_key
        self._attr_device_class = SLEEP_SCORE.device_class
        self._attr_state_class = SLEEP_SCORE.state_class
        self._attr_native_unit_of_measurement = SLEEP_SCORE.unit
        self._attr_suggested_display_precision = 0
        self._attr_entity_registry_enabled_default = False

    @property
    def native_value(self) -> int | None:
        """Return the computed sleep score, or None when no sleep data is available."""
        summary = self.coordinator.sleep
        if summary is None:
            return None
        total_sleep = summary.core_minutes + summary.deep_minutes + summary.rem_minutes
        if total_sleep <= 0:
            return None
        return compute_sleep_score(summary)

    @property
    def extra_state_attributes(self) -> dict[str, float | str]:
        """Return the phase breakdown and night boundaries."""
        summary = self.coordinator.sleep
        if summary is None:
            return {}
        total_sleep = summary.core_minutes + summary.deep_minutes + summary.rem_minutes
        attributes: dict[str, float | str] = {
            "core_minutes": summary.core_minutes,
            "deep_minutes": summary.deep_minutes,
            "rem_minutes": summary.rem_minutes,
            "awake_minutes": summary.awake_minutes,
            "total_sleep_minutes": total_sleep,
            "night_start": summary.night_start.isoformat(),
            "night_end": summary.night_end.isoformat(),
        }
        return attributes
