"""Newest sexual activity sample."""

from __future__ import annotations

from collections.abc import Mapping

from .sync_models import SexualActivityRecord


def latest_sexual_activity(
    samples: Mapping[str, SexualActivityRecord],
) -> SexualActivityRecord | None:
    """Return the sample with the newest end time."""
    if not samples:
        return None
    return max(samples.values(), key=lambda item: item.end)
