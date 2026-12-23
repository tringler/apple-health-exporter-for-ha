"""Metric ids that use dedicated Apple Health sensors instead of generic ones."""

from __future__ import annotations

DEDICATED_METRIC_IDS: frozenset[str] = frozenset(
    {
        "sexualActivity",
        "menstrualFlow",
    }
)
