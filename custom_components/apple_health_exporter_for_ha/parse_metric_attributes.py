"""Parse optional metric attributes."""

from __future__ import annotations

from typing import Any

from .round_health_value import round_health_value


def parse_metric_attributes(value: Any) -> dict[str, float | str]:
    """Return trusted metric attributes, or an empty dict when omitted."""
    from .parse_sync_payload import PayloadError

    if value is None:
        return {}
    if not isinstance(value, dict):
        raise PayloadError("metric.attributes must be an object")
    parsed: dict[str, float | str] = {}
    for key, item in value.items():
        if not isinstance(key, str) or not key.strip():
            raise PayloadError("metric.attributes keys must be non-empty strings")
        parsed[key.strip()] = _parse_attribute_value(item)
    return parsed


def _parse_attribute_value(value: Any) -> float | str:
    """Return one attribute as a rounded number or a string."""
    from .parse_sync_payload import PayloadError

    if isinstance(value, str):
        return value
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise PayloadError("metric.attributes values must be strings or numbers")
    return round_health_value(float(value))
