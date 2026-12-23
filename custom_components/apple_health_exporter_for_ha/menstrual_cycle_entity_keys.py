"""Entity keys for optional Apple Health menstrual cycle entities."""

from __future__ import annotations

MENSTRUAL_CYCLE_ENTITY_KEYS: frozenset[str] = frozenset(
    {
        "last_menstrual_cycle_duration",
        "last_period_start",
        "menstrual_cycle",
    }
)

MENSTRUAL_CYCLE_OPTIONAL_FLAG = "menstrual_cycle_entities_optional"
