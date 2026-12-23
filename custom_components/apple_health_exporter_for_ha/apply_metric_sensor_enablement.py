"""Apply Apple Health metric sensor enablement for one config entry."""

from __future__ import annotations

from homeassistant.core import HomeAssistant

from .coordinator import AppleHealthConfigEntry
from .disable_optional_menstrual_cycle_entities import (
    disable_optional_menstrual_cycle_entities,
)
from .disable_optional_metric_sensors import disable_optional_metric_sensors
from .disable_optional_sexual_activity_entities import (
    disable_optional_sexual_activity_entities,
)
from .enable_metric_sensors_with_data import enable_metric_sensors_with_data
from .enable_sensors_with_data_enabled import enable_sensors_with_data_enabled


def apply_metric_sensor_enablement(
    hass: HomeAssistant, entry: AppleHealthConfigEntry
) -> bool:
    """Enable sensors with data, or keep the one-time default disablement."""
    disable_optional_sexual_activity_entities(hass, entry)
    disable_optional_menstrual_cycle_entities(hass, entry)
    if enable_sensors_with_data_enabled(entry):
        return enable_metric_sensors_with_data(hass, entry)
    disable_optional_metric_sensors(hass, entry)
    return False
