"""Frontend registration for Apple Health copy buttons."""

from __future__ import annotations

import logging
from pathlib import Path

from homeassistant.components.frontend import add_extra_js_url
from homeassistant.components.http import StaticPathConfig
from homeassistant.core import HomeAssistant

_LOGGER = logging.getLogger(__name__)

FRONTEND_URL_PATH = "/apple_health_exporter_for_ha_frontend"
FRONTEND_SCRIPT = "apple-health-copy.js"
DATA_FRONTEND_REGISTERED = "apple_health_exporter_for_ha_frontend_registered"


async def register_frontend(hass: HomeAssistant) -> None:
    """Serve the copy-button script once the frontend and HTTP server are available."""
    if hass.data.get(DATA_FRONTEND_REGISTERED):
        return
    if "frontend" not in hass.config.components or hass.http is None:
        _LOGGER.debug("Skipping Apple Health frontend registration because frontend or HTTP is missing")
        return

    frontend_dir = Path(__file__).parent / "frontend"
    await hass.http.async_register_static_paths(
        [StaticPathConfig(FRONTEND_URL_PATH, str(frontend_dir), False)]
    )
    add_extra_js_url(hass, f"{FRONTEND_URL_PATH}/{FRONTEND_SCRIPT}?v=4")
    hass.data[DATA_FRONTEND_REGISTERED] = True
    _LOGGER.debug("Registered Apple Health copy-button script at %s", FRONTEND_SCRIPT)
