# File: test_device_name.py
# Description: Tests that the synced iPhone stays on the setup device and keeps the setup title.

"""Device name and identifier tests."""

from __future__ import annotations

from typing import Any

from pytest_homeassistant.common import MockConfigEntry
from pytest_homeassistant.typing import ClientSessionGenerator

from custom_components.apple_health_exporter_for_ha.const import DOMAIN, MANUFACTURER
from custom_components.apple_health_exporter_for_ha.remove_legacy_iphone_device import (
    remove_legacy_iphone_device,
)
from homeassistant.core import HomeAssistant
from homeassistant.helpers import device_registry as dr
from homeassistant.helpers import entity_registry as er


async def test_sync_keeps_setup_device_and_title(
    hass: HomeAssistant,
    hass_client: ClientSessionGenerator,
    mock_config_entry: MockConfigEntry,
    webhook_id: str,
    secret: str,
    sync_payload: dict[str, Any],
) -> None:
    """A sync updates the setup device and does not create a second iPhone."""
    mock_config_entry.add_to_hass(hass)
    assert await hass.config_entries.async_setup(mock_config_entry.entry_id)
    await hass.async_block_till_done()

    client = await hass_client()
    response = await client.post(
        f"/api/webhook/{webhook_id}",
        json=sync_payload,
        headers={"Authorization": f"Bearer {secret}"},
    )
    assert response.status == 200
    await hass.async_block_till_done()

    registry = dr.async_get(hass)
    device = registry.async_get_device_by_identifier(
        (DOMAIN, mock_config_entry.entry_id), mock_config_entry.entry_id
    )
    assert device is not None
    assert device.name == "Apple Health"
    assert (
        registry.async_get_device_by_identifier(
            (DOMAIN, "iphone-1"), mock_config_entry.entry_id
        )
        is None
    )
    devices = dr.async_entries_for_config_entry(registry, mock_config_entry.entry_id)
    assert len(devices) == 1


async def test_generic_iphone_name_keeps_setup_title(
    hass: HomeAssistant,
    hass_client: ClientSessionGenerator,
    mock_config_entry: MockConfigEntry,
    webhook_id: str,
    secret: str,
    sync_payload: dict[str, Any],
) -> None:
    """The generic iOS name leaves the integration title on the device."""
    mock_config_entry.add_to_hass(hass)
    assert await hass.config_entries.async_setup(mock_config_entry.entry_id)
    await hass.async_block_till_done()

    payload = dict(sync_payload)
    payload["device"] = {**sync_payload["device"], "name": "iPhone"}
    client = await hass_client()
    response = await client.post(
        f"/api/webhook/{webhook_id}",
        json=payload,
        headers={"Authorization": f"Bearer {secret}"},
    )
    assert response.status == 200
    await hass.async_block_till_done()

    device = dr.async_get(hass).async_get_device_by_identifier(
        (DOMAIN, mock_config_entry.entry_id), mock_config_entry.entry_id
    )
    assert device is not None
    assert device.name == "Apple Health"


async def test_legacy_vendor_device_is_removed_when_empty(
    hass: HomeAssistant,
    mock_config_entry: MockConfigEntry,
) -> None:
    """A leftover vendor-id device is removed after its entities are gone."""
    mock_config_entry.add_to_hass(hass)
    registry = dr.async_get(hass)
    legacy = registry.async_get_or_create(
        config_entry_id=mock_config_entry.entry_id,
        identifiers={(DOMAIN, "iphone-1")},
        manufacturer=MANUFACTURER,
        name="iPhone",
    )
    remove_legacy_iphone_device(hass, mock_config_entry.entry_id, "iphone-1")
    assert registry.async_get(legacy.id) is None


async def test_legacy_vendor_device_stays_while_entities_remain(
    hass: HomeAssistant,
    mock_config_entry: MockConfigEntry,
) -> None:
    """The old device stays until its entities have moved."""
    mock_config_entry.add_to_hass(hass)
    registry = dr.async_get(hass)
    legacy = registry.async_get_or_create(
        config_entry_id=mock_config_entry.entry_id,
        identifiers={(DOMAIN, "iphone-1")},
        manufacturer=MANUFACTURER,
        name="iPhone",
    )
    er.async_get(hass).async_get_or_create(
        "sensor",
        DOMAIN,
        "legacy-steps",
        config_entry=mock_config_entry,
        device_id=legacy.id,
    )
    remove_legacy_iphone_device(hass, mock_config_entry.entry_id, "iphone-1")
    assert registry.async_get(legacy.id) is not None

    remove_legacy_iphone_device(hass, mock_config_entry.entry_id, "")
    remove_legacy_iphone_device(hass, mock_config_entry.entry_id, mock_config_entry.entry_id)
    remove_legacy_iphone_device(hass, mock_config_entry.entry_id, "missing-vendor")

    merged = registry.async_get_or_create(
        config_entry_id=mock_config_entry.entry_id,
        identifiers={(DOMAIN, "iphone-2"), (DOMAIN, mock_config_entry.entry_id)},
        manufacturer=MANUFACTURER,
        name="Apple Health",
    )
    remove_legacy_iphone_device(hass, mock_config_entry.entry_id, "iphone-2")
    assert registry.async_get(merged.id) is not None
