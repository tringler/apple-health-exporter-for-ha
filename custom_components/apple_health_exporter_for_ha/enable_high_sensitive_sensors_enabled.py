"""Option helper for enabling Apple Health high-sensitive sensors."""

from __future__ import annotations

from .const import (
    CONF_ENABLE_HIGH_SENSITIVE_SENSORS,
    DEFAULT_ENABLE_HIGH_SENSITIVE_SENSORS,
)
from .coordinator import AppleHealthConfigEntry


def enable_high_sensitive_sensors_enabled(entry: AppleHealthConfigEntry) -> bool:
    """Return True when sexual activity and menstrual cycle entities should start enabled."""
    return bool(
        entry.options.get(
            CONF_ENABLE_HIGH_SENSITIVE_SENSORS,
            DEFAULT_ENABLE_HIGH_SENSITIVE_SENSORS,
        )
    )
