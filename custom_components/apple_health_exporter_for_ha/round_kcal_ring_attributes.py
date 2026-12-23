"""Round Move ring kilocalorie attributes to whole numbers."""

from __future__ import annotations


def round_kcal_ring_attributes(
    attributes: dict[str, float | str],
) -> dict[str, float | str]:
    """Return ring attributes with kilocalorie Move values as whole numbers."""
    from .round_kcal_value import round_kcal_value

    if attributes.get("move_unit") != "kcal":
        return attributes
    rounded = dict(attributes)
    for key in ("move", "move_goal"):
        value = rounded.get(key)
        if isinstance(value, bool) or not isinstance(value, (int, float)):
            continue
        rounded[key] = round_kcal_value(float(value))
    return rounded
