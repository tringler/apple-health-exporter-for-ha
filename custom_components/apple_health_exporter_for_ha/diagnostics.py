"""Diagnostics for the Apple Health integration."""

from __future__ import annotations

from typing import Any, cast

from homeassistant.const import CONF_WEBHOOK_ID
from homeassistant.core import HomeAssistant

from .const import CONF_SECRET
from .coordinator import AppleHealthConfigEntry
from .redact_diagnostics import redact_diagnostics

TO_REDACT = {CONF_SECRET, CONF_WEBHOOK_ID, "id", "device_id", "unique_id"}


async def async_get_config_entry_diagnostics(
    hass: HomeAssistant, entry: AppleHealthConfigEntry
) -> dict[str, Any]:
    """Return redacted diagnostics for one Apple Health config entry."""
    coordinator = entry.runtime_data
    payload = {
        "entry": {
            "title": entry.title,
            "data": dict(entry.data),
            "options": dict(entry.options),
            "unique_id": entry.unique_id,
        },
        "last_sync": None
        if coordinator.last_sync is None
        else coordinator.last_sync.isoformat(),
        "available": coordinator.available,
        "auth_failed": coordinator.auth_failed,
        "metric_ids": sorted(coordinator.metrics),
        "workout_count": len(coordinator.workouts),
        "sexual_activity_count": len(coordinator.sexual_activity),
        "menstrual_flow_count": len(coordinator.menstrual_flow),
        "device": None
        if coordinator.device is None
        else {
            "id": coordinator.device.id,
            "name": coordinator.device.name,
            "model": coordinator.device.model,
            "sw_version": coordinator.device.sw_version,
        },
    }
    return cast(dict[str, Any], redact_diagnostics(payload, TO_REDACT))
