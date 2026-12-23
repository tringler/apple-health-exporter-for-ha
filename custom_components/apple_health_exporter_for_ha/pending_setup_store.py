"""Temporary setup state for an unfinished Apple Health config flow."""

from __future__ import annotations

from dataclasses import dataclass


@dataclass
class PendingSetup:
    """Credentials and ping result for one unfinished setup webhook."""

    secret: str
    ping_ok: bool = False
    device_id: str | None = None


_PENDING: dict[str, PendingSetup] = {}


def store_pending_setup(webhook_id: str, secret: str) -> None:
    """Remember the secret for a setup webhook that is not a config entry yet."""
    _PENDING[webhook_id] = PendingSetup(secret=secret)


def get_pending_setup(webhook_id: str) -> PendingSetup | None:
    """Return the unfinished setup for a webhook id, if one exists."""
    return _PENDING.get(webhook_id)


def mark_pending_ping(webhook_id: str, device_id: str) -> None:
    """Record a successful iPhone ping and the device id from that ping."""
    pending = _PENDING.get(webhook_id)
    if pending is None:
        return
    pending.ping_ok = True
    pending.device_id = device_id


def clear_pending_setup(webhook_id: str) -> None:
    """Drop unfinished setup state after the flow ends."""
    _PENDING.pop(webhook_id, None)


def pending_setup_webhook_ids() -> tuple[str, ...]:
    """Return the webhook ids of unfinished setup flows."""
    return tuple(_PENDING)


def reset_pending_setups() -> None:
    """Drop every unfinished setup. Tests use this to isolate flows."""
    _PENDING.clear()
