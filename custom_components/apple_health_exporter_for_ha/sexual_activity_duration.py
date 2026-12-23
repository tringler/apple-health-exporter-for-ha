"""Sexual Activity duration in minutes."""

from __future__ import annotations

from .round_health_reading import round_health_reading
from .sync_models import SexualActivityRecord


def sexual_activity_duration(sample: SexualActivityRecord) -> float | None:
    """Return the recorded sample duration in minutes, if Health stored a range."""
    if sample.end <= sample.start:
        return None
    minutes = (sample.end - sample.start).total_seconds() / 60.0
    return round_health_reading(minutes, "min")
