"""Entity keys for optional Apple Health high-sensitive entities."""

from __future__ import annotations

from .menstrual_cycle_entity_keys import MENSTRUAL_CYCLE_ENTITY_KEYS
from .sexual_activity_entity_keys import SEXUAL_ACTIVITY_ENTITY_KEYS

HIGH_SENSITIVE_ENTITY_KEYS: frozenset[str] = (
    SEXUAL_ACTIVITY_ENTITY_KEYS | MENSTRUAL_CYCLE_ENTITY_KEYS
)
