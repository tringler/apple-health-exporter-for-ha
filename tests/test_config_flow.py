# File: test_config_flow.py
# Description: Config flow, reconfigure, reauth, and options tests.

"""Config flow tests."""

from __future__ import annotations

from unittest.mock import patch

from pytest_homeassistant.common import MockConfigEntry
from pytest_homeassistant.typing import ClientSessionGenerator

from custom_components.apple_health_exporter_for_ha.const import (
    CONF_ENABLE_HIGH_SENSITIVE_SENSORS,
    CONF_ENABLE_SENSORS_WITH_DATA,
    CONF_SECRET,
    CONF_STALE_AFTER_HOURS,
    DOMAIN,
)
from custom_components.apple_health_exporter_for_ha.pending_setup_store import (
    get_pending_setup,
    pending_setup_webhook_ids,
)
from homeassistant.config_entries import SOURCE_REAUTH, SOURCE_RECONFIGURE
from homeassistant.const import CONF_NAME, CONF_WEBHOOK_ID
from homeassistant.core import HomeAssistant
from homeassistant.data_entry_flow import FlowResultType
from homeassistant.helpers.network import NoURLAvailableError


def _pending_webhook_id() -> str:
    """Return the webhook id of the open setup flow."""
    webhook_ids = pending_setup_webhook_ids()
    assert len(webhook_ids) == 1
    return webhook_ids[0]


async def _ping_webhook(
    hass_client: ClientSessionGenerator,
    webhook_id: str,
    secret: str,
    device_id: str = "iphone-1",
) -> None:
    """Send the iPhone ping that proves the webhook and secret work."""
    client = await hass_client()
    response = await client.post(
        f"/api/webhook/{webhook_id}",
        json={
            "schema_version": 1,
            "kind": "ping",
            "device": {"id": device_id, "name": "", "model": "iPhone", "sw_version": "1.0.0"},
        },
        headers={"Authorization": f"Bearer {secret}"},
    )
    assert response.status == 200
    assert await response.text() == "ok"


async def _start_confirm(hass: HomeAssistant) -> dict:
    """Open the user flow and reach the credential step."""
    result = await hass.config_entries.flow.async_init(DOMAIN, context={"source": "user"})
    assert result["type"] is FlowResultType.FORM
    result = await hass.config_entries.flow.async_configure(
        result["flow_id"], {CONF_NAME: "Apple Health"}
    )
    assert result["type"] is FlowResultType.FORM
    assert result["step_id"] == "confirm"
    return result


async def test_user_flow_creates_entry(
    hass: HomeAssistant, hass_client: ClientSessionGenerator, mock_generate_url: None
) -> None:
    """The user flow creates an entry after the iPhone ping succeeds."""
    result = await _start_confirm(hass)
    schema_keys = {str(key) for key in result["data_schema"].schema}
    assert schema_keys == {"webhook_url", "secret"}

    webhook_id = _pending_webhook_id()
    pending = get_pending_setup(webhook_id)
    assert pending is not None
    await _ping_webhook(hass_client, webhook_id, pending.secret)

    result = await hass.config_entries.flow.async_configure(result["flow_id"], {})
    assert result["type"] is FlowResultType.CREATE_ENTRY
    assert result["data"][CONF_WEBHOOK_ID] == webhook_id
    assert result["data"][CONF_SECRET]
    assert result["result"].unique_id == "iphone-1"


async def test_user_flow_cannot_connect(
    hass: HomeAssistant, hass_client: ClientSessionGenerator, mock_generate_url: None
) -> None:
    """Setup fails when Home Assistant has no URL, then recovers."""
    result = await hass.config_entries.flow.async_init(DOMAIN, context={"source": "user"})
    with patch(
        "custom_components.apple_health_exporter_for_ha.config_flow.prepare_webhook_credentials",
        side_effect=NoURLAvailableError,
    ):
        result = await hass.config_entries.flow.async_configure(
            result["flow_id"], {CONF_NAME: "Apple Health"}
        )
    assert result["type"] is FlowResultType.FORM
    assert result["errors"] == {"base": "cannot_connect"}

    result = await hass.config_entries.flow.async_configure(
        result["flow_id"], {CONF_NAME: "Apple Health"}
    )
    assert result["type"] is FlowResultType.FORM
    assert result["step_id"] == "confirm"

    webhook_id = _pending_webhook_id()
    pending = get_pending_setup(webhook_id)
    assert pending is not None
    await _ping_webhook(hass_client, webhook_id, pending.secret)
    result = await hass.config_entries.flow.async_configure(result["flow_id"], {})
    assert result["type"] is FlowResultType.CREATE_ENTRY
    assert result["result"].unique_id == "iphone-1"


async def test_user_flow_requires_iphone_ping(
    hass: HomeAssistant, hass_client: ClientSessionGenerator, mock_generate_url: None
) -> None:
    """Confirm stays open until the iPhone ping succeeds, then recovers."""
    result = await _start_confirm(hass)
    result = await hass.config_entries.flow.async_configure(result["flow_id"], {})
    assert result["type"] is FlowResultType.FORM
    assert result["errors"] == {"base": "cannot_connect"}

    webhook_id = _pending_webhook_id()
    pending = get_pending_setup(webhook_id)
    assert pending is not None
    await _ping_webhook(hass_client, webhook_id, pending.secret)
    result = await hass.config_entries.flow.async_configure(result["flow_id"], {})
    assert result["type"] is FlowResultType.CREATE_ENTRY
    assert result["result"].unique_id == "iphone-1"


async def test_user_flow_rejects_duplicate_iphone(
    hass: HomeAssistant, hass_client: ClientSessionGenerator, mock_generate_url: None
) -> None:
    """The same iPhone cannot finish setup twice."""
    first = await _start_confirm(hass)
    webhook_id = _pending_webhook_id()
    pending = get_pending_setup(webhook_id)
    assert pending is not None
    await _ping_webhook(hass_client, webhook_id, pending.secret)
    created = await hass.config_entries.flow.async_configure(first["flow_id"], {})
    assert created["type"] is FlowResultType.CREATE_ENTRY

    second = await _start_confirm(hass)
    webhook_id = _pending_webhook_id()
    pending = get_pending_setup(webhook_id)
    assert pending is not None
    await _ping_webhook(hass_client, webhook_id, pending.secret)
    duplicate = await hass.config_entries.flow.async_configure(second["flow_id"], {})
    assert duplicate["type"] is FlowResultType.ABORT
    assert duplicate["reason"] == "already_configured"


async def test_reconfigure_rotates_secret(
    hass: HomeAssistant,
    hass_client: ClientSessionGenerator,
    mock_config_entry: MockConfigEntry,
    webhook_id: str,
    mock_generate_url: None,
) -> None:
    """Reconfigure stores a new secret after the iPhone ping succeeds."""
    mock_config_entry.add_to_hass(hass)
    assert await hass.config_entries.async_setup(mock_config_entry.entry_id)
    result = await hass.config_entries.flow.async_init(
        DOMAIN,
        context={"source": SOURCE_RECONFIGURE, "entry_id": mock_config_entry.entry_id},
    )
    assert result["step_id"] == "reconfigure"
    result = await hass.config_entries.flow.async_configure(result["flow_id"], {})
    assert result["type"] is FlowResultType.FORM
    assert result["errors"] == {"base": "cannot_connect"}

    pending_secret = mock_config_entry.runtime_data.pending_secret
    assert pending_secret is not None
    await _ping_webhook(hass_client, webhook_id, pending_secret)
    result = await hass.config_entries.flow.async_configure(result["flow_id"], {})
    assert result["type"] is FlowResultType.ABORT
    assert result["reason"] == "reconfigure_successful"
    assert mock_config_entry.data[CONF_SECRET] != "test-secret"
    await hass.async_block_till_done()
    assert await hass.config_entries.async_unload(mock_config_entry.entry_id)


async def test_reconfigure_cannot_connect(
    hass: HomeAssistant,
    hass_client: ClientSessionGenerator,
    mock_config_entry: MockConfigEntry,
    webhook_id: str,
) -> None:
    """Reconfigure aborts when no webhook URL exists, then recovers."""
    mock_config_entry.add_to_hass(hass)
    assert await hass.config_entries.async_setup(mock_config_entry.entry_id)
    with patch(
        "custom_components.apple_health_exporter_for_ha.config_flow.webhook.async_generate_url",
        side_effect=NoURLAvailableError,
    ):
        result = await hass.config_entries.flow.async_init(
            DOMAIN,
            context={"source": SOURCE_RECONFIGURE, "entry_id": mock_config_entry.entry_id},
        )
    assert result["type"] is FlowResultType.ABORT

    with patch(
        "custom_components.apple_health_exporter_for_ha.config_flow.webhook.async_generate_url",
        return_value="http://homeassistant.local:8123/api/webhook/generated",
    ):
        result = await hass.config_entries.flow.async_init(
            DOMAIN,
            context={"source": SOURCE_RECONFIGURE, "entry_id": mock_config_entry.entry_id},
        )
        pending_secret = mock_config_entry.runtime_data.pending_secret
        assert pending_secret is not None
        await _ping_webhook(hass_client, webhook_id, pending_secret)
        result = await hass.config_entries.flow.async_configure(result["flow_id"], {})
    assert result["type"] is FlowResultType.ABORT
    assert result["reason"] == "reconfigure_successful"
    await hass.async_block_till_done()
    assert await hass.config_entries.async_unload(mock_config_entry.entry_id)


async def test_reconfigure_without_loaded_entry(
    hass: HomeAssistant, mock_config_entry: MockConfigEntry, mock_generate_url: None
) -> None:
    """Reconfigure stays open when the entry is not loaded, then can be aborted."""
    mock_config_entry.add_to_hass(hass)
    result = await hass.config_entries.flow.async_init(
        DOMAIN,
        context={"source": SOURCE_RECONFIGURE, "entry_id": mock_config_entry.entry_id},
    )
    assert result["step_id"] == "reconfigure"
    result = await hass.config_entries.flow.async_configure(result["flow_id"], {})
    assert result["type"] is FlowResultType.FORM
    assert result["errors"] == {"base": "cannot_connect"}
    hass.config_entries.flow.async_abort(result["flow_id"])


async def test_reauth_rotates_secret(
    hass: HomeAssistant,
    hass_client: ClientSessionGenerator,
    mock_config_entry: MockConfigEntry,
    webhook_id: str,
    mock_generate_url: None,
) -> None:
    """Reauth stores a new secret after the iPhone ping succeeds."""
    mock_config_entry.add_to_hass(hass)
    assert await hass.config_entries.async_setup(mock_config_entry.entry_id)
    result = await mock_config_entry.start_reauth_flow(hass)
    assert result["step_id"] == "reauth_confirm"
    result = await hass.config_entries.flow.async_configure(result["flow_id"], {})
    assert result["type"] is FlowResultType.FORM
    assert result["errors"] == {"base": "cannot_connect"}

    pending_secret = mock_config_entry.runtime_data.pending_secret
    assert pending_secret is not None
    await _ping_webhook(hass_client, webhook_id, pending_secret)
    result = await hass.config_entries.flow.async_configure(result["flow_id"], {})
    assert result["type"] is FlowResultType.ABORT
    assert result["reason"] == "reauth_successful"
    assert mock_config_entry.data[CONF_SECRET] != "test-secret"
    await hass.async_block_till_done()
    assert await hass.config_entries.async_unload(mock_config_entry.entry_id)


async def test_reauth_cannot_connect(
    hass: HomeAssistant,
    hass_client: ClientSessionGenerator,
    mock_config_entry: MockConfigEntry,
    webhook_id: str,
) -> None:
    """Reauth aborts when no webhook URL exists, then recovers."""
    mock_config_entry.add_to_hass(hass)
    assert await hass.config_entries.async_setup(mock_config_entry.entry_id)
    with patch(
        "custom_components.apple_health_exporter_for_ha.config_flow.webhook.async_generate_url",
        side_effect=NoURLAvailableError,
    ):
        result = await hass.config_entries.flow.async_init(
            DOMAIN,
            context={"source": SOURCE_REAUTH, "entry_id": mock_config_entry.entry_id},
        )
    assert result["type"] is FlowResultType.ABORT

    with patch(
        "custom_components.apple_health_exporter_for_ha.config_flow.webhook.async_generate_url",
        return_value="http://homeassistant.local:8123/api/webhook/generated",
    ):
        result = await mock_config_entry.start_reauth_flow(hass)
        pending_secret = mock_config_entry.runtime_data.pending_secret
        assert pending_secret is not None
        await _ping_webhook(hass_client, webhook_id, pending_secret)
        result = await hass.config_entries.flow.async_configure(result["flow_id"], {})
    assert result["type"] is FlowResultType.ABORT
    assert result["reason"] == "reauth_successful"
    await hass.async_block_till_done()
    assert await hass.config_entries.async_unload(mock_config_entry.entry_id)


async def test_options_flow(
    hass: HomeAssistant, mock_config_entry: MockConfigEntry
) -> None:
    """Options store the stale timeout and both sensor enablement switches."""
    mock_config_entry.add_to_hass(hass)
    assert await hass.config_entries.async_setup(mock_config_entry.entry_id)
    result = await hass.config_entries.options.async_init(mock_config_entry.entry_id)
    assert result["type"] is FlowResultType.FORM
    result = await hass.config_entries.options.async_configure(
        result["flow_id"],
        {
            CONF_STALE_AFTER_HOURS: 12,
            CONF_ENABLE_SENSORS_WITH_DATA: True,
            CONF_ENABLE_HIGH_SENSITIVE_SENSORS: True,
        },
    )
    assert result["type"] is FlowResultType.CREATE_ENTRY
    assert mock_config_entry.options[CONF_STALE_AFTER_HOURS] == 12
    assert mock_config_entry.options[CONF_ENABLE_SENSORS_WITH_DATA] is True
    assert mock_config_entry.options[CONF_ENABLE_HIGH_SENSITIVE_SENSORS] is True
    await hass.async_block_till_done()
    assert await hass.config_entries.async_unload(mock_config_entry.entry_id)
