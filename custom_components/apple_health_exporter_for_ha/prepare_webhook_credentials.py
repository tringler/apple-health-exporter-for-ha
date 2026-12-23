"""Generate Apple Health webhook credentials."""

from __future__ import annotations

import secrets

from homeassistant.components import webhook
from homeassistant.core import HomeAssistant


def prepare_webhook_credentials(hass: HomeAssistant) -> tuple[str, str, str]:
    """Return a new webhook id, secret, and URL. Raises if HA has no URL."""
    webhook_id = webhook.async_generate_id()
    secret = secrets.token_hex(16)
    webhook_url = webhook.async_generate_url(hass, webhook_id)
    return webhook_id, secret, webhook_url
