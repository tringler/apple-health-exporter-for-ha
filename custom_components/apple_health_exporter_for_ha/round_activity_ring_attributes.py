"""Round Activity ring attributes for their units."""

from __future__ import annotations

from .round_kcal_ring_attributes import round_kcal_ring_attributes
from .round_ring_attribute_keys import round_ring_attribute_keys


def round_activity_ring_attributes(
    attributes: dict[str, float | str],
) -> dict[str, float | str]:
    """Return ring attributes with Move, Exercise, and Stand as whole numbers."""
    rounded = round_kcal_ring_attributes(attributes)
    move_unit = rounded.get("move_unit")
    if isinstance(move_unit, str) and move_unit:
        rounded = round_ring_attribute_keys(rounded, ("move", "move_goal"), move_unit)
    rounded = round_ring_attribute_keys(rounded, ("exercise", "exercise_goal"), "min")
    return round_ring_attribute_keys(
        rounded, ("stand", "stand_goal"), "h", "appleStandHour"
    )
