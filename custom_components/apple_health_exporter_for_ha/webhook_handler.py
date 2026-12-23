"""Webhook handler for Apple Health syncs."""

from __future__ import annotations

from http import HTTPStatus
import logging

from aiohttp.web import HTTPRequestEntityTooLarge, Request, Response

from homeassistant.core import HomeAssistant

from .apply_metric_sensor_enablement import apply_metric_sensor_enablement
from .authenticate_webhook import extract_webhook_secret
from .const import KIND_PING
from .coordinator import AppleHealthConfigEntry
from .parse_sync_payload import PayloadError, parse_sync_payload
from .reload_after_enabling_sensors import reload_after_enabling_sensors

_LOGGER = logging.getLogger(__name__)


async def async_handle_webhook(
    hass: HomeAssistant, webhook_id: str, request: Request
) -> Response:
    """Authenticate and apply one iPhone webhook request."""
    entry = _entry_for_webhook(hass, webhook_id)
    coordinator = None if entry is None else getattr(entry, "runtime_data", None)
    if entry is None or coordinator is None:
        return Response(status=HTTPStatus.NOT_FOUND)
    secret = extract_webhook_secret(request)
    if not coordinator.secret_matches(secret):
        await coordinator.async_handle_auth_failure()
        return Response(status=HTTPStatus.UNAUTHORIZED)

    try:
        body = await request.json()
        payload = parse_sync_payload(body)
    except HTTPRequestEntityTooLarge:
        _LOGGER.warning("Apple Health payload exceeded the Home Assistant size limit")
        return Response(
            status=HTTPStatus.REQUEST_ENTITY_TOO_LARGE, text="payload too large"
        )
    except (ValueError, PayloadError) as err:
        _LOGGER.debug("Rejected Apple Health payload: %s", err)
        return Response(status=HTTPStatus.BAD_REQUEST, text=str(err))
    except Exception:
        _LOGGER.exception("Apple Health payload could not be read")
        return Response(status=HTTPStatus.BAD_REQUEST, text="invalid payload")

    if payload.kind == KIND_PING:
        return Response(status=HTTPStatus.OK, text="ok")

    try:
        await coordinator.async_apply_payload(payload)
    except ValueError as err:
        return Response(status=HTTPStatus.CONFLICT, text=str(err))
    except Exception:
        _LOGGER.exception("Apple Health sync failed")
        return Response(status=HTTPStatus.INTERNAL_SERVER_ERROR, text="sync failed")

    if apply_metric_sensor_enablement(hass, entry):
        reload_after_enabling_sensors(hass, entry)
    return Response(status=HTTPStatus.OK, text="ok")


def _entry_for_webhook(
    hass: HomeAssistant, webhook_id: str
) -> AppleHealthConfigEntry | None:
    """Find the config entry that owns a webhook id."""
    from homeassistant.const import CONF_WEBHOOK_ID

    from .const import DOMAIN

    for entry in hass.config_entries.async_entries(DOMAIN):
        if entry.data.get(CONF_WEBHOOK_ID) == webhook_id:
            return entry
    return None
