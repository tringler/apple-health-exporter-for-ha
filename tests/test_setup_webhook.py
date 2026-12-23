# File: test_setup_webhook.py
# Description: Tests the temporary setup webhook that waits for the iPhone ping.

"""Setup webhook tests."""

from __future__ import annotations

from pytest_homeassistant.typing import ClientSessionGenerator

from custom_components.apple_health_exporter_for_ha.const import DOMAIN
from custom_components.apple_health_exporter_for_ha.pending_setup_store import (
    clear_pending_setup,
    get_pending_setup,
    pending_setup_webhook_ids,
)
from homeassistant.const import CONF_NAME
from homeassistant.core import HomeAssistant
from homeassistant.data_entry_flow import FlowResultType


async def _open_setup(hass: HomeAssistant) -> str:
    """Open the setup confirm step and return its webhook id."""
    result = await hass.config_entries.flow.async_init(DOMAIN, context={"source": "user"})
    result = await hass.config_entries.flow.async_configure(
        result["flow_id"], {CONF_NAME: "Apple Health"}
    )
    assert result["type"] is FlowResultType.FORM
    webhook_ids = pending_setup_webhook_ids()
    assert len(webhook_ids) == 1
    return webhook_ids[0]


async def test_setup_webhook_rejects_bad_requests(
    hass: HomeAssistant, hass_client: ClientSessionGenerator, mock_generate_url: None
) -> None:
    """The setup webhook rejects a missing secret, a bad body, and a ping without a device."""
    webhook_id = await _open_setup(hass)
    pending = get_pending_setup(webhook_id)
    assert pending is not None
    client = await hass_client()

    unauthorized = await client.post(
        f"/api/webhook/{webhook_id}",
        json={"schema_version": 1, "kind": "ping"},
        headers={"Authorization": "Bearer wrong"},
    )
    assert unauthorized.status == 401

    invalid = await client.post(
        f"/api/webhook/{webhook_id}",
        data="not-json",
        headers={"Authorization": f"Bearer {pending.secret}"},
    )
    assert invalid.status == 400

    no_device = await client.post(
        f"/api/webhook/{webhook_id}",
        json={"schema_version": 1, "kind": "ping"},
        headers={"Authorization": f"Bearer {pending.secret}"},
    )
    assert no_device.status == 400

    sync = await client.post(
        f"/api/webhook/{webhook_id}",
        json={
            "schema_version": 1,
            "kind": "sync",
            "device": {"id": "iphone-1"},
            "synced_at": "2026-12-21T12:00:00+00:00",
        },
        headers={"Authorization": f"Bearer {pending.secret}"},
    )
    assert sync.status == 400


async def test_setup_webhook_missing_pending_state(
    hass: HomeAssistant, hass_client: ClientSessionGenerator, mock_generate_url: None
) -> None:
    """A registered setup webhook without pending state returns not found."""
    webhook_id = await _open_setup(hass)
    pending = get_pending_setup(webhook_id)
    assert pending is not None
    clear_pending_setup(webhook_id)
    client = await hass_client()
    response = await client.post(
        f"/api/webhook/{webhook_id}",
        json={
            "schema_version": 1,
            "kind": "ping",
            "device": {"id": "iphone-1"},
        },
        headers={"Authorization": f"Bearer {pending.secret}"},
    )
    assert response.status == 404
