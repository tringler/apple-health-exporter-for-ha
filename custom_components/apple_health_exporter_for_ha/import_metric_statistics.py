"""Import Apple Health history as recorder statistics."""

from __future__ import annotations

from collections.abc import Iterable
import logging

from homeassistant.components.recorder.models import (
    StatisticData,
    StatisticMeanType,
    StatisticMetaData,
)
from homeassistant.components.recorder.statistics import async_import_statistics
from homeassistant.core import HomeAssistant
from homeassistant.helpers.recorder import DATA_INSTANCE

from .metric_catalog import catalog_entry_for
from .supported_statistic_unit_class import supported_statistic_unit_class
from .sync_models import HistorySeries

_LOGGER = logging.getLogger(__name__)


def import_metric_statistics(
    hass: HomeAssistant,
    statistic_id: str,
    series: HistorySeries,
    starting_sum: float = 0.0,
) -> float:
    """Import one history series into the recorder for an existing sensor entity.

    The statistic_id must be the sensor entity_id. Empty series are ignored.
    Returns the cumulative sum after this series so a later chunk can continue it.
    """
    if not series.points:
        return starting_sum
    if DATA_INSTANCE not in hass.data:
        _LOGGER.warning("Recorder is not ready; skipped history import for %s", statistic_id)
        return starting_sum

    entry = catalog_entry_for(series.id, series.aggregation, series.unit)
    metadata = StatisticMetaData(
        mean_type=StatisticMeanType.ARITHMETIC if entry.has_mean else StatisticMeanType.NONE,
        has_sum=entry.has_sum,
        name=None,
        source="recorder",
        statistic_id=statistic_id,
        unit_class=supported_statistic_unit_class(entry.unit_class),
        unit_of_measurement=entry.unit or series.unit or None,
    )
    statistics = list(
        _statistic_rows(series, entry.has_sum, entry.has_mean, starting_sum)
    )
    if not statistics:
        return starting_sum
    async_import_statistics(hass, metadata, statistics)
    _LOGGER.debug(
        "Imported %s history points for %s",
        len(statistics),
        statistic_id,
    )
    last_sum = statistics[-1].get("sum")
    if isinstance(last_sum, (int, float)):
        return float(last_sum)
    return starting_sum


def _statistic_rows(
    series: HistorySeries,
    has_sum: bool,
    has_mean: bool,
    starting_sum: float = 0.0,
) -> Iterable[StatisticData]:
    """Convert history points into recorder statistic rows."""
    running_sum = starting_sum
    for point in series.points:
        row: StatisticData = {"start": point.start}
        if has_sum:
            bucket = point.sum if point.sum is not None else point.state
            if bucket is None:
                continue
            running_sum += bucket
            row["state"] = bucket
            row["sum"] = running_sum
        if has_mean:
            mean = point.mean if point.mean is not None else point.state
            if mean is None and not has_sum:
                continue
            if mean is not None:
                row["mean"] = mean
                row["min"] = point.min if point.min is not None else mean
                row["max"] = point.max if point.max is not None else mean
                row["state"] = mean
        if "state" not in row and "mean" not in row and "sum" not in row:
            continue
        yield row
