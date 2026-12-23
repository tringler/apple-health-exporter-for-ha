"""Achieved Activity ring values."""

from __future__ import annotations

from .activity_ring_number import activity_ring_number
from .sync_models import MetricSample

_RING_KEYS = {
    "move": "move",
    "exercise": "exercise",
    "stand": "stand",
}


def activity_ring_achieved(sample: MetricSample | None, ring: str) -> float | None:
    """Return how much of one Activity ring is already filled today."""
    key = _RING_KEYS.get(ring)
    if key is None:
        return None
    return activity_ring_number(sample, key)
