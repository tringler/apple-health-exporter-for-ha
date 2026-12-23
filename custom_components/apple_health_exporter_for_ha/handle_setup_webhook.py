"""Webhook handler used only while the Apple Health config flow is open."""

from __future__ import annotations

from http import HTTPStatus

from aiohttp.web import Request, Response

from homeassistant.core import HomeAssistant

from .authenticate_webhook import extract_webhook_secret, webhook_secret_matches
from .const import KIND_PING
from .parse_sync_payload import PayloadError, parse_sync_payload
from .pending_setup_store import get_pending_setup, mark_pending_ping


async def async_handle_setup_webhook(
    hass: HomeAssistant, webhook_id: str, request: Request
) -> Response:
    """Authenticate a setup ping and remember that the iPhone reached Home Assistant."""
    pending = get_pending_setup(webhook_id)
    if pending is None:
        return Response(status=HTTPStatus.NOT_FOUND)
    if not webhook_secret_matches(extract_webhook_secret(request), pending.secret):
        return Response(status=HTTPStatus.UNAUTHORIZED)

    try:
        payload = parse_sync_payload(await request.json())
    except (ValueError, PayloadError):
        return Response(status=HTTPStatus.BAD_REQUEST, text="invalid payload")

    if payload.kind != KIND_PING or payload.device is None:
        return Response(status=HTTPStatus.BAD_REQUEST, text="setup requires a ping with device id")

    mark_pending_ping(webhook_id, payload.device.id)
    return Response(status=HTTPStatus.OK, text="ok")
