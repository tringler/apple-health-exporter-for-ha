"""Constants for the Apple Health integration."""

from __future__ import annotations

from typing import Final

DOMAIN: Final = "apple_health_exporter_for_ha"
MANUFACTURER: Final = "Apple"
SCHEMA_VERSION: Final = 1

CONF_SECRET: Final = "secret"
CONF_STALE_AFTER_HOURS: Final = "stale_after_hours"
CONF_ENABLE_SENSORS_WITH_DATA: Final = "enable_sensors_with_data"
CONF_ENABLE_HIGH_SENSITIVE_SENSORS: Final = "enable_high_sensitive_sensors"

DEFAULT_NAME: Final = "Apple Health Exporter for HA"
DEFAULT_STALE_AFTER_HOURS: Final = 36
DEFAULT_ENABLE_SENSORS_WITH_DATA: Final = False
DEFAULT_ENABLE_HIGH_SENSITIVE_SENSORS: Final = False
MIN_STALE_AFTER_HOURS: Final = 1
MAX_STALE_AFTER_HOURS: Final = 168

STORAGE_VERSION: Final = 1
STORAGE_KEY_PREFIX: Final = "apple_health_exporter_for_ha"

EVENT_SYNC: Final = "apple_health_exporter_for_ha_sync"
EVENT_WORKOUT: Final = "apple_health_exporter_for_ha_workout"

HEADER_SECRET: Final = "X-Apple-Health-Secret"

ISSUE_NO_SYNC: Final = "no_sync"
ISSUE_STALE: Final = "stale_sync"
ISSUE_AUTH: Final = "invalid_secret"

ATTR_ACTIVITY: Final = "activity"
ATTR_SOURCE: Final = "source"
ATTR_START: Final = "start"
ATTR_END: Final = "end"
ATTR_DURATION_MIN: Final = "duration_min"
ATTR_ENERGY_KCAL: Final = "energy_kcal"
ATTR_WORKOUT_UUID: Final = "workout_uuid"

KIND_PING: Final = "ping"
KIND_SYNC: Final = "sync"

AGGREGATION_SUM_TODAY: Final = "sumToday"
AGGREGATION_LATEST: Final = "latest"
AGGREGATION_SLEEP: Final = "sleepLastNight"
SUM_AGGREGATIONS: Final = frozenset(
    {
        AGGREGATION_SUM_TODAY,
        "categoryCountToday",
        "categoryDurationToday",
        "sampleCount",
    }
)
