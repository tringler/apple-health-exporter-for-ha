"""Format Activity ring numbers for display."""

from __future__ import annotations

from .round_health_value import round_health_value


def format_ring_number(value: float) -> str:
    """Return a ring reading without trailing zeros."""
    rounded = round_health_value(value)
    if rounded == int(rounded):
        return str(int(rounded))
    return f"{rounded:.2f}".rstrip("0").rstrip(".")
