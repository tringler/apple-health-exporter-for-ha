"""Entity keys for optional Apple Health sexual activity entities."""

from __future__ import annotations

SEXUAL_ACTIVITY_ENTITY_KEYS: frozenset[str] = frozenset(
    {
        "last_sexual_activity",
        "last_sexual_activity_duration",
        "sexual_activity",
    }
)

SEXUAL_ACTIVITY_OPTIONAL_FLAG = "sexual_activity_entities_optional"
