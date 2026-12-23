"""Round named Activity ring attributes for one unit."""

from __future__ import annotations

from .round_health_reading import round_health_reading


def round_ring_attribute_keys(
    attributes: dict[str, float | str],
    keys: tuple[str, ...],
    unit: str,
    metric_id: str = "",
) -> dict[str, float | str]:
    """Return ring attributes with the named numeric keys rounded for the unit."""
    rounded = dict(attributes)
    for key in keys:
        value = rounded.get(key)
        if isinstance(value, bool) or not isinstance(value, (int, float)):
            continue
        rounded[key] = round_health_reading(float(value), unit, metric_id)
    return rounded
