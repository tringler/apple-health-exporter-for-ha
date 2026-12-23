# File: test_statistics.py
# Description: Tests history import helpers, including empty and incomplete buckets.

"""Statistics import tests."""

from __future__ import annotations

from unittest.mock import patch

from custom_components.apple_health_exporter_for_ha.import_metric_statistics import import_metric_statistics
from custom_components.apple_health_exporter_for_ha.last_statistic_sum_before import (
    last_statistic_sum_before,
)
from custom_components.apple_health_exporter_for_ha.parse_sync_payload import parse_sync_payload
from custom_components.apple_health_exporter_for_ha.supported_statistic_unit_class import (
    supported_statistic_unit_class,
)
from homeassistant.core import HomeAssistant
from homeassistant.util import dt as dt_util


def test_sound_pressure_is_not_a_statistics_unit_class() -> None:
    """Audio history must import without a converter Home Assistant rejects."""
    assert supported_statistic_unit_class("mass") == "mass"
    assert supported_statistic_unit_class("sound_pressure") is None
    assert supported_statistic_unit_class(None) is None


async def test_import_skips_empty_and_incomplete_points(
    recorder_mock: None, hass: HomeAssistant, sync_payload: dict
) -> None:
    """Empty series and buckets without values are ignored."""
    payload = parse_sync_payload(sync_payload)
    with patch(
        "custom_components.apple_health_exporter_for_ha.import_metric_statistics.async_import_statistics"
    ) as mocked:
        import_metric_statistics(hass, "sensor.tom_iphone_steps", payload.history[0])
        assert mocked.called

        empty = parse_sync_payload(
            {
                **sync_payload,
                "history": [
                    {
                        "id": "stepCount",
                        "unit": "steps",
                        "aggregation": "sumToday",
                        "points": [],
                    }
                ],
            }
        )
        import_metric_statistics(hass, "sensor.tom_iphone_steps", empty.history[0])

        incomplete = parse_sync_payload(
            {
                **sync_payload,
                "history": [
                    {
                        "id": "stepCount",
                        "unit": "steps",
                        "aggregation": "sumToday",
                        "points": [{"start": "2026-12-20T10:00:00+00:00"}],
                    },
                    {
                        "id": "heartRate",
                        "unit": "bpm",
                        "aggregation": "latest",
                        "points": [{"start": "2026-12-20T10:00:00+00:00"}],
                    },
                ],
            }
        )
        import_metric_statistics(hass, "sensor.tom_iphone_steps", incomplete.history[0])
        import_metric_statistics(hass, "sensor.tom_iphone_heart_rate", incomplete.history[1])

        state_only = parse_sync_payload(
            {
                **sync_payload,
                "history": [
                    {
                        "id": "heartRate",
                        "unit": "bpm",
                        "aggregation": "latest",
                        "points": [
                            {"start": "2026-12-20T10:00:00+00:00", "state": 71}
                        ],
                    }
                ],
            }
        )
        import_metric_statistics(hass, "sensor.tom_iphone_heart_rate", state_only.history[0])

        audio = parse_sync_payload(
            {
                **sync_payload,
                "history": [
                    {
                        "id": "environmentalAudioExposure",
                        "unit": "dB",
                        "aggregation": "latest",
                        "points": [
                            {
                                "start": "2026-12-20T10:00:00+00:00",
                                "state": 62,
                                "mean": 62,
                                "min": 50,
                                "max": 74,
                            }
                        ],
                    }
                ],
            }
        )
        import_metric_statistics(
            hass, "sensor.tom_iphone_environmental_audio", audio.history[0]
        )
        assert mocked.call_args.args[1]["unit_class"] is None


async def test_history_chunk_continues_running_sum(
    recorder_mock: None, hass: HomeAssistant, sync_payload: dict
) -> None:
    """A later history chunk continues the cumulative sum from the previous chunk."""
    first = parse_sync_payload(
        {
            **sync_payload,
            "history": [
                {
                    "id": "stepCount",
                    "unit": "steps",
                    "aggregation": "sumToday",
                    "points": [
                        {
                            "start": "2026-12-20T10:00:00+00:00",
                            "sum": 400,
                            "state": 400,
                        }
                    ],
                }
            ],
        }
    )
    second = parse_sync_payload(
        {
            **sync_payload,
            "history": [
                {
                    "id": "stepCount",
                    "unit": "steps",
                    "aggregation": "sumToday",
                    "points": [
                        {
                            "start": "2026-12-20T11:00:00+00:00",
                            "sum": 150,
                            "state": 150,
                        }
                    ],
                }
            ],
        }
    )
    with patch(
        "custom_components.apple_health_exporter_for_ha.import_metric_statistics.async_import_statistics"
    ) as mocked:
        ending_sum = import_metric_statistics(
            hass, "sensor.tom_iphone_steps", first.history[0]
        )
        assert ending_sum == 400
        continued = import_metric_statistics(
            hass,
            "sensor.tom_iphone_steps",
            second.history[0],
            starting_sum=ending_sum,
        )
        assert continued == 550
        imported_rows = mocked.call_args.args[2]
        assert imported_rows[0]["sum"] == 550


async def test_last_statistic_sum_before_defaults_to_zero(
    recorder_mock: None, hass: HomeAssistant
) -> None:
    """A missing recorder series starts a delta import at zero."""
    assert (
        last_statistic_sum_before(
            hass, "sensor.tom_iphone_steps", dt_util.utcnow()
        )
        == 0.0
    )


async def test_delta_import_continues_previous_sum(
    recorder_mock: None, hass: HomeAssistant, sync_payload: dict
) -> None:
    """A later delta window continues the last stored cumulative sum."""
    first = parse_sync_payload(
        {
            **sync_payload,
            "history": [
                {
                    "id": "stepCount",
                    "unit": "steps",
                    "aggregation": "sumToday",
                    "points": [
                        {
                            "start": "2026-12-20T10:00:00+00:00",
                            "sum": 400,
                            "state": 400,
                        }
                    ],
                }
            ],
        }
    )
    import_metric_statistics(hass, "sensor.tom_iphone_steps", first.history[0])
    await hass.async_block_till_done()
    start = dt_util.parse_datetime("2026-12-20T11:00:00+00:00")
    assert start is not None
    previous = last_statistic_sum_before(hass, "sensor.tom_iphone_steps", start)
    assert previous == 400.0


def test_last_statistic_sum_before_without_recorder(hass: HomeAssistant) -> None:
    """A missing recorder returns zero instead of raising."""
    hass.data.pop("recorder_instance", None)
    from homeassistant.helpers.recorder import DATA_INSTANCE

    hass.data.pop(DATA_INSTANCE, None)
    naive_start = dt_util.utcnow().replace(tzinfo=None)
    assert last_statistic_sum_before(hass, "sensor.tom_iphone_steps", naive_start) == 0.0


async def test_last_statistic_sum_before_handles_query_errors(
    recorder_mock: None, hass: HomeAssistant
) -> None:
    """A recorder query failure starts the next import at zero."""
    with patch(
        "custom_components.apple_health_exporter_for_ha.last_statistic_sum_before.statistics_during_period",
        side_effect=RuntimeError("recorder failed"),
    ):
        assert (
            last_statistic_sum_before(
                hass, "sensor.tom_iphone_steps", dt_util.utcnow()
            )
            == 0.0
        )


async def test_last_statistic_sum_before_ignores_missing_sum(
    recorder_mock: None, hass: HomeAssistant
) -> None:
    """A statistic row without a numeric sum starts the next import at zero."""
    with patch(
        "custom_components.apple_health_exporter_for_ha.last_statistic_sum_before.statistics_during_period",
        return_value={"sensor.tom_iphone_steps": [{"sum": None}]},
    ):
        assert (
            last_statistic_sum_before(
                hass, "sensor.tom_iphone_steps", dt_util.utcnow()
            )
            == 0.0
        )
