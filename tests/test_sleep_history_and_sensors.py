"""Tests for sleep phase sensors, calendar enablement, and full history import."""

from __future__ import annotations

from datetime import UTC, datetime, timedelta
from typing import Any
from unittest.mock import patch

from pytest_homeassistant.common import MockConfigEntry
from pytest_homeassistant.typing import ClientSessionGenerator

from custom_components.apple_health_exporter_for_ha.const import (
    CONF_ENABLE_SENSORS_WITH_DATA,
    DOMAIN,
)
from custom_components.apple_health_exporter_for_ha.metric_catalog import (
    METRIC_CATALOG,
)
from custom_components.apple_health_exporter_for_ha.metric_has_synced_data import (
    metric_has_synced_data,
)
from custom_components.apple_health_exporter_for_ha.sleep_calendar import (
    AppleHealthSleepCalendar,
)
from custom_components.apple_health_exporter_for_ha.sleep_sensors import (
    AppleHealthSleepPhaseSensor,
    AppleHealthSleepScoreSensor,
)
from custom_components.apple_health_exporter_for_ha.sync_models import (
    HistoryPoint,
    HistorySeries,
    SleepSegment,
    SleepSummary,
)
from homeassistant.core import HomeAssistant
from homeassistant.helpers import entity_registry as er


def test_sleep_phase_keys_are_in_metric_catalog() -> None:
    """All sleep phase and score ids have catalog entries for history import."""
    for key in (
        "sleep_core_minutes",
        "sleep_deep_minutes",
        "sleep_rem_minutes",
        "sleep_awake_minutes",
        "sleep_score",
    ):
        assert key in METRIC_CATALOG
        assert METRIC_CATALOG[key].has_mean is True
        assert METRIC_CATALOG[key].has_sum is False


async def test_sleep_sync_enables_phase_sensors_and_calendar_and_imports_history(
    hass: HomeAssistant,
    hass_client: ClientSessionGenerator,
    mock_config_entry: MockConfigEntry,
    webhook_id: str,
    secret: str,
    sync_payload: dict[str, Any],
) -> None:
    """Syncing sleep data enables phase sensors + calendar and imports phase + score history."""
    mock_config_entry.add_to_hass(hass)
    hass.config_entries.async_update_entry(
        mock_config_entry, options={CONF_ENABLE_SENSORS_WITH_DATA: True}
    )
    assert await hass.config_entries.async_setup(mock_config_entry.entry_id)
    await hass.async_block_till_done()

    registry = er.async_get(hass)
    for key in ("sleep_core_minutes", "sleep_deep_minutes", "sleep_rem_minutes", "sleep_awake_minutes", "sleep_score"):
        entity_id = registry.async_get_entity_id("sensor", DOMAIN, f"{mock_config_entry.entry_id}_{key}")
        assert entity_id is not None
        assert registry.async_get(entity_id).disabled_by is not None
    cal_id = registry.async_get_entity_id("calendar", DOMAIN, f"{mock_config_entry.entry_id}_sleep_calendar")
    assert cal_id is not None
    assert registry.async_get(cal_id).disabled_by is not None

    sync_payload["sleep"] = {
        "night_start": "2026-12-23T18:00:00+00:00",
        "night_end": "2026-12-24T18:00:00+00:00",
        "core_minutes": 240,
        "deep_minutes": 90,
        "rem_minutes": 100,
        "awake_minutes": 15,
        "segments": [
            {
                "start": "2026-12-23T23:00:00+00:00",
                "end": "2026-12-24T01:00:00+00:00",
                "phase": "core",
            },
            {
                "start": "2026-12-24T01:00:00+00:00",
                "end": "2026-12-24T02:40:00+00:00",
                "phase": "rem",
            },
        ],
    }
    sync_payload["history"] = [
        {
            "id": "sleep_core_minutes",
            "unit": "min",
            "aggregation": "sleepLastNight",
            "points": [{"start": "2026-12-23T18:00:00+00:00", "mean": 240, "state": 240}],
        },
        {
            "id": "sleep_deep_minutes",
            "unit": "min",
            "aggregation": "sleepLastNight",
            "points": [{"start": "2026-12-23T18:00:00+00:00", "mean": 90, "state": 90}],
        },
        {
            "id": "sleep_rem_minutes",
            "unit": "min",
            "aggregation": "sleepLastNight",
            "points": [{"start": "2026-12-23T18:00:00+00:00", "mean": 100, "state": 100}],
        },
        {
            "id": "sleep_awake_minutes",
            "unit": "min",
            "aggregation": "sleepLastNight",
            "points": [{"start": "2026-12-23T18:00:00+00:00", "mean": 15, "state": 15}],
        },
    ]

    imported_ids: list[str] = []

    def _fake_import(hass_arg: Any, statistic_id: str, series: HistorySeries, starting_sum: float = 0.0) -> float:
        imported_ids.append(series.id)
        return starting_sum

    with patch(
        "custom_components.apple_health_exporter_for_ha.coordinator.import_metric_statistics",
        side_effect=_fake_import,
    ):
        client = await hass_client()
        response = await client.post(
            f"/api/webhook/{webhook_id}",
            json=sync_payload,
            headers={"Authorization": f"Bearer {secret}"},
        )
        assert response.status == 200
        await hass.async_block_till_done()

    assert set(imported_ids) >= {
        "sleep_core_minutes",
        "sleep_deep_minutes",
        "sleep_rem_minutes",
        "sleep_awake_minutes",
        "sleep_score",
    }

    for key, expected in (
        ("sleep_core_minutes", "240.0"),
        ("sleep_deep_minutes", "90.0"),
        ("sleep_rem_minutes", "100.0"),
        ("sleep_awake_minutes", "15.0"),
    ):
        assert metric_has_synced_data(mock_config_entry, key)
        entity_id = registry.async_get_entity_id("sensor", DOMAIN, f"{mock_config_entry.entry_id}_{key}")
        assert entity_id is not None
        assert registry.async_get(entity_id).disabled_by is None
        state = hass.states.get(entity_id)
        assert state is not None
        assert state.state == expected

    score_id = registry.async_get_entity_id("sensor", DOMAIN, f"{mock_config_entry.entry_id}_sleep_score")
    assert score_id is not None
    score_state = hass.states.get(score_id)
    assert score_state is not None
    assert int(score_state.state) > 80

    assert registry.async_get(cal_id).disabled_by is None
    calendar = hass.data["calendar"].get_entity(cal_id)
    assert calendar.event is not None
    events = await calendar.async_get_events(
        hass,
        datetime(2026, 12, 23, 0, 0, tzinfo=UTC),
        datetime(2026, 12, 25, 0, 0, tzinfo=UTC),
    )
    assert len(events) == 2
    assert events[1].summary == "REM Sleep"
    assert await hass.config_entries.async_unload(mock_config_entry.entry_id)


def test_sleep_sensors_return_zero_and_empty_attributes_when_appropriate(
    hass: HomeAssistant,
    mock_config_entry: MockConfigEntry,
) -> None:
    """Phase sensors expose 0.0 when summary exists with zero minutes and None when missing."""
    from custom_components.apple_health_exporter_for_ha.coordinator import (
        AppleHealthCoordinator,
    )

    coordinator = AppleHealthCoordinator(hass, mock_config_entry)
    rem = AppleHealthSleepPhaseSensor(coordinator, "sleep_rem_minutes")
    score = AppleHealthSleepScoreSensor(coordinator)
    cal = AppleHealthSleepCalendar(coordinator)

    assert rem.native_value is None
    assert rem.extra_state_attributes == {}
    assert score.native_value is None
    assert score.extra_state_attributes == {}
    assert cal.event is None

    now = datetime.now(tz=UTC)
    coordinator.sleep = SleepSummary(
        night_start=now - timedelta(hours=8),
        night_end=now + timedelta(hours=8),
        core_minutes=300,
        deep_minutes=60,
        rem_minutes=0,
        awake_minutes=10,
        segments=(SleepSegment(start=now - timedelta(minutes=30), end=now + timedelta(minutes=30), phase="core"),),
    )
    assert rem.native_value == 0.0
    assert "night_start" in rem.extra_state_attributes
    assert score.native_value is not None
    assert score.extra_state_attributes["total_sleep_minutes"] == 360
    assert cal.event is not None
