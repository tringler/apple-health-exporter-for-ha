# File: test_frontend.py
# Description: Tests registration of the Apple Health copy-button frontend script.

"""Frontend registration tests."""

from __future__ import annotations

from unittest.mock import AsyncMock, MagicMock, patch

from custom_components.apple_health_exporter_for_ha.register_frontend import (
    DATA_FRONTEND_REGISTERED,
    FRONTEND_SCRIPT,
    FRONTEND_URL_PATH,
    register_frontend,
)
from homeassistant.core import HomeAssistant


async def test_register_frontend_skips_without_http(hass: HomeAssistant) -> None:
    """Registration is skipped when the HTTP server is missing."""
    hass.http = None
    await register_frontend(hass)
    assert DATA_FRONTEND_REGISTERED not in hass.data


async def test_register_frontend_skips_without_frontend(hass: HomeAssistant) -> None:
    """Registration is skipped when the frontend component is not loaded."""
    hass.http = MagicMock()
    await register_frontend(hass)
    assert DATA_FRONTEND_REGISTERED not in hass.data


async def test_register_frontend_adds_copy_script(hass: HomeAssistant) -> None:
    """The copy-button script is served and loaded once."""
    hass.config.components.add("frontend")
    hass.http = MagicMock()
    hass.http.async_register_static_paths = AsyncMock()

    with patch("custom_components.apple_health_exporter_for_ha.register_frontend.add_extra_js_url") as add_js:
        await register_frontend(hass)
        await register_frontend(hass)

    hass.http.async_register_static_paths.assert_awaited_once()
    add_js.assert_called_once_with(hass, f"{FRONTEND_URL_PATH}/{FRONTEND_SCRIPT}?v=4")
    assert hass.data[DATA_FRONTEND_REGISTERED] is True
