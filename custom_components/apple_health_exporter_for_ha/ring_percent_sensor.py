"""Activity ring percent sensor."""

from __future__ import annotations

from homeassistant.components.sensor import SensorEntity
from homeassistant.const import PERCENTAGE

from .activity_ring_goal import activity_ring_goal
from .activity_ring_metrics_achieved import activity_ring_metrics_achieved
from .activity_ring_metrics_percent import activity_ring_metrics_percent
from .coordinator import AppleHealthCoordinator
from .entity import AppleHealthEntity
from .metric_catalog import MetricCatalogEntry

_RING_BY_KEY = {
    "move_ring_percent": "move",
    "exercise_ring_percent": "exercise",
    "stand_ring_percent": "stand",
}


class AppleHealthRingPercentSensor(AppleHealthEntity, SensorEntity):
    """Sensor for today's Move, Exercise, or Stand ring completion percent."""

    def __init__(
        self,
        coordinator: AppleHealthCoordinator,
        key: str,
        catalog: MetricCatalogEntry,
    ) -> None:
        """Create a ring percent sensor from the catalog."""
        super().__init__(coordinator, key)
        self._catalog = catalog
        self._ring = _RING_BY_KEY[key]
        self._attr_translation_key = catalog.translation_key
        self._attr_state_class = catalog.state_class
        self._attr_native_unit_of_measurement = PERCENTAGE

    @property
    def native_value(self) -> float | None:
        """Return today's completion percent for this ring."""
        return activity_ring_metrics_percent(self.coordinator.metrics, self._ring)

    @property
    def extra_state_attributes(self) -> dict[str, float]:
        """Return the achieved ring value and today's goal."""
        attributes: dict[str, float] = {}
        achieved = activity_ring_metrics_achieved(self.coordinator.metrics, self._ring)
        goal = activity_ring_goal(
            self.coordinator.metrics.get("activitySummary"), self._ring
        )
        if achieved is not None:
            attributes["achieved"] = achieved
        if goal is not None:
            attributes["goal"] = goal
        return attributes
