"""Diagnostics redaction."""

from __future__ import annotations

from collections.abc import Mapping
from typing import Any

REDACTED = "**REDACTED**"


def redact_diagnostics(value: Any, keys: set[str]) -> Any:
    """Return a copy of value with matching keys replaced."""
    if isinstance(value, Mapping):
        return {
            key: REDACTED if key in keys else redact_diagnostics(item, keys)
            for key, item in value.items()
        }
    if isinstance(value, list):
        return [redact_diagnostics(item, keys) for item in value]
    return value
