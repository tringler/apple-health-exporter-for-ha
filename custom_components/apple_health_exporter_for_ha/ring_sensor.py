"""Activity ring sensor."""

from __future__ import annotations

from homeassistant.components.sensor import SensorDeviceClass, SensorEntity

from .activity_ring_goal import activity_ring_goal
from .activity_ring_metrics_achieved import activity_ring_metrics_achieved
from .activity_ring_metrics_device_class import activity_ring_metrics_device_class
from .activity_ring_metrics_unit import activity_ring_metrics_unit
from .activity_ring_metrics_percent import activity_ring_metrics_percent
from .coordinator import AppleHealthCoordinator
from .entity import AppleHealthEntity
from .metric_catalog import MetricCatalogEntry
from .reading_uses_whole_number import reading_uses_whole_number
from .ring_rounding_metric_id import ring_rounding_metric_id
from .round_health_reading import round_health_reading
from .sync_models import MetricSample

_RING_BY_KEY = {
    "move_ring": "move",
    "exercise_ring": "exercise",
    "stand_ring": "stand",
}


class AppleHealthRingSensor(AppleHealthEntity, SensorEntity):
    """Sensor for today's achieved Move, Exercise, or Stand ring value."""

    def __init__(
        self,
        coordinator: AppleHealthCoordinator,
        key: str,
        catalog: MetricCatalogEntry,
    ) -> None:
        """Create a ring sensor from the catalog."""
        super().__init__(coordinator, key)
        self._catalog = catalog
        self._ring = _RING_BY_KEY[key]
        self._attr_translation_key = catalog.translation_key
        self._attr_state_class = catalog.state_class

    @property
    def suggested_display_precision(self) -> int | None:
        """Show whole-number ring values without decimal places."""
        if reading_uses_whole_number(
            ring_rounding_metric_id(self._ring), self.native_unit_of_measurement
        ):
            return 0
        return None

    def _sample(self) -> MetricSample | None:
        """Return the latest Activity Rings sample, if one has been synced."""
        return self.coordinator.metrics.get("activitySummary")

    @property
    def native_value(self) -> float | None:
        """Return today's achieved value for this ring."""
        achieved = activity_ring_metrics_achieved(self.coordinator.metrics, self._ring)
        if achieved is None:
            return None
        unit = activity_ring_metrics_unit(self.coordinator.metrics, self._ring) or ""
        return round_health_reading(
            achieved, unit, ring_rounding_metric_id(self._ring)
        )

    @property
    def native_unit_of_measurement(self) -> str | None:
        """Return the unit that matches the current Move mode or ring."""
        return activity_ring_metrics_unit(self.coordinator.metrics, self._ring)

    @property
    def device_class(self) -> SensorDeviceClass | None:
        """Return energy or duration according to the current ring unit."""
        return activity_ring_metrics_device_class(self.coordinator.metrics, self._ring)

    @property
    def extra_state_attributes(self) -> dict[str, float]:
        """Return the ring goal and completion percent."""
        sample = self._sample()
        attributes: dict[str, float] = {}
        goal = activity_ring_goal(sample, self._ring)
        percent = activity_ring_metrics_percent(self.coordinator.metrics, self._ring)
        if goal is not None:
            unit = activity_ring_metrics_unit(self.coordinator.metrics, self._ring) or ""
            attributes["goal"] = round_health_reading(
                goal, unit, ring_rounding_metric_id(self._ring)
            )
        if percent is not None:
            attributes["percent"] = percent
        return attributes
