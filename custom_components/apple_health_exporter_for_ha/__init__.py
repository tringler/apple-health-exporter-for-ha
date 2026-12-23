"""Apple Health integration."""

from __future__ import annotations

from homeassistant.components import webhook
from homeassistant.const import CONF_WEBHOOK_ID, Platform
from homeassistant.core import HomeAssistant
from homeassistant.exceptions import ConfigEntryNotReady
from homeassistant.helpers import config_validation as cv
from homeassistant.helpers import device_registry as dr
from homeassistant.helpers.typing import ConfigType

from .apply_metric_sensor_enablement import apply_metric_sensor_enablement
from .const import DOMAIN
from .mark_menstrual_cycle_optional_applied import mark_menstrual_cycle_optional_applied
from .mark_sexual_activity_optional_applied import mark_sexual_activity_optional_applied
from .remove_menstrual_flow_metric_sensor import remove_menstrual_flow_metric_sensor
from .remove_sexual_activity_metric_sensor import remove_sexual_activity_metric_sensor
from .coordinator import AppleHealthConfigEntry, AppleHealthCoordinator
from .register_frontend import register_frontend
from .webhook_handler import async_handle_webhook

# Restrict YAML setup; Apple Health is added only through the config flow.
CONFIG_SCHEMA = cv.config_entry_only_config_schema(DOMAIN)
PLATFORMS = [Platform.SENSOR, Platform.CALENDAR]


async def async_setup(hass: HomeAssistant, config: ConfigType) -> bool:
    """Register the copy-button frontend when the integration is loaded."""
    await register_frontend(hass)
    return True


async def async_setup_entry(hass: HomeAssistant, entry: AppleHealthConfigEntry) -> bool:
    """Set up Apple Health from a config entry."""
    await register_frontend(hass)
    webhook_id = entry.data.get(CONF_WEBHOOK_ID)
    if not webhook_id:
        raise ConfigEntryNotReady(
            translation_domain=DOMAIN,
            translation_key="webhook_id_missing",
        )

    coordinator = AppleHealthCoordinator(hass, entry)
    await coordinator.async_load()
    await coordinator.async_start()
    entry.runtime_data = coordinator

    webhook.async_register(
        hass,
        DOMAIN,
        entry.title,
        webhook_id,
        async_handle_webhook,
        allowed_methods=["POST", "PUT"],
    )
    entry.async_on_unload(lambda: webhook.async_unregister(hass, webhook_id))

    apply_metric_sensor_enablement(hass, entry)
    remove_sexual_activity_metric_sensor(hass, entry)
    remove_menstrual_flow_metric_sensor(hass, entry)
    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)
    apply_metric_sensor_enablement(hass, entry)
    remove_sexual_activity_metric_sensor(hass, entry)
    remove_menstrual_flow_metric_sensor(hass, entry)
    mark_sexual_activity_optional_applied(hass, entry)
    mark_menstrual_cycle_optional_applied(hass, entry)
    if coordinator.device is not None:
        await coordinator.async_bind_device(coordinator.device)
    return True


async def async_unload_entry(hass: HomeAssistant, entry: AppleHealthConfigEntry) -> bool:
    """Unload a config entry and persist the last snapshot."""
    unload_ok = await hass.config_entries.async_unload_platforms(entry, PLATFORMS)
    if unload_ok:
        await entry.runtime_data.async_shutdown()
    return unload_ok


async def async_remove_config_entry_device(
    hass: HomeAssistant,
    entry: AppleHealthConfigEntry,
    device: dr.DeviceEntry,
) -> bool:
    """Allow the user to remove a stale iPhone device."""
    await entry.runtime_data.async_clear_device()
    return True
