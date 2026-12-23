"""Webhook authentication helpers."""

from __future__ import annotations

from hmac import compare_digest

from aiohttp.web import Request

from .const import HEADER_SECRET


def extract_webhook_secret(request: Request) -> str | None:
    """Read the shared secret from Authorization or the dedicated header."""
    header_secret = request.headers.get(HEADER_SECRET)
    if header_secret:
        return header_secret.strip()

    authorization = request.headers.get("Authorization", "")
    if authorization.lower().startswith("bearer "):
        return authorization[7:].strip()
    return None


def webhook_secret_matches(provided: str | None, expected: str) -> bool:
    """Return True when the provided secret matches the stored secret."""
    if not provided or not expected:
        return False
    return compare_digest(provided, expected)
