"""Base entity for the Apple Health integration."""

from __future__ import annotations

from homeassistant.helpers.device_registry import DeviceInfo
from homeassistant.helpers.entity import Entity

from .const import DOMAIN, MANUFACTURER
from .coordinator import AppleHealthCoordinator


class AppleHealthEntity(Entity):
    """Base class that binds an entity to the synced iPhone."""

    _attr_has_entity_name = True
    _attr_should_poll = False

    def __init__(self, coordinator: AppleHealthCoordinator, key: str) -> None:
        """Store the coordinator and unique entity key."""
        self.coordinator = coordinator
        self._key = key
        self._attr_unique_id = f"{coordinator.entry.entry_id}_{key}"

    @property
    def device_info(self) -> DeviceInfo:
        """Return the iPhone device that owns this entity."""
        device = self.coordinator.device
        model = device.model if device is not None else "iPhone"
        sw_version = device.sw_version if device is not None else None
        return DeviceInfo(
            identifiers={(DOMAIN, self.coordinator.entry.entry_id)},
            manufacturer=MANUFACTURER,
            name=self.coordinator.entry.title,
            model=model,
            sw_version=sw_version,
        )

    @property
    def available(self) -> bool:
        """Return False when the last iPhone sync is stale."""
        return self.coordinator.available

    async def async_added_to_hass(self) -> None:
        """Subscribe to coordinator updates."""
        self.async_on_remove(
            self.coordinator.async_add_listener(self.async_write_ha_state)
        )
