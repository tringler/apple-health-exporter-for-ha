"""Look up the cumulative statistic sum before a delta import."""

from __future__ import annotations

from datetime import datetime, timedelta
import logging

from homeassistant.components.recorder.statistics import statistics_during_period
from homeassistant.core import HomeAssistant
from homeassistant.helpers.recorder import DATA_INSTANCE
from homeassistant.util import dt as dt_util

_LOGGER = logging.getLogger(__name__)


def last_statistic_sum_before(
    hass: HomeAssistant, statistic_id: str, start: datetime
) -> float:
    """Return the last imported sum before start, or 0 when none exists."""
    if DATA_INSTANCE not in hass.data:
        return 0.0
    window_start = start - timedelta(days=3650)
    if window_start.tzinfo is None:
        window_start = window_start.replace(tzinfo=dt_util.UTC)
    end = start if start.tzinfo is not None else start.replace(tzinfo=dt_util.UTC)
    try:
        rows = statistics_during_period(
            hass,
            window_start,
            end,
            {statistic_id},
            "hour",
            None,
            {"sum"},
        )
    except Exception:
        _LOGGER.exception("Could not read the previous statistic sum for %s", statistic_id)
        return 0.0
    series = rows.get(statistic_id) or []
    if not series:
        return 0.0
    last_sum = series[-1].get("sum")
    if isinstance(last_sum, (int, float)):
        return float(last_sum)
    return 0.0
