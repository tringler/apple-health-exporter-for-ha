"""Option helper for enabling Apple Health sensors that have data."""

from __future__ import annotations

from .const import CONF_ENABLE_SENSORS_WITH_DATA, DEFAULT_ENABLE_SENSORS_WITH_DATA
from .coordinator import AppleHealthConfigEntry


def enable_sensors_with_data_enabled(entry: AppleHealthConfigEntry) -> bool:
    """Return True when synced metric sensors should start enabled."""
    return bool(
        entry.options.get(
            CONF_ENABLE_SENSORS_WITH_DATA, DEFAULT_ENABLE_SENSORS_WITH_DATA
        )
    )
