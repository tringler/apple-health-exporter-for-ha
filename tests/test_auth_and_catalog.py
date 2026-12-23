# File: test_auth_and_catalog.py
# Description: Tests webhook secret checks and metric catalog fallbacks.

"""Authentication and catalog tests."""

from __future__ import annotations

from aiohttp.test_utils import make_mocked_request

from custom_components.apple_health_exporter_for_ha.authenticate_webhook import (
    extract_webhook_secret,
    webhook_secret_matches,
)
from custom_components.apple_health_exporter_for_ha.metric_catalog import catalog_entry_for
from custom_components.apple_health_exporter_for_ha.metric_enabled_by_default import (
    metric_enabled_by_default,
)
from custom_components.apple_health_exporter_for_ha.workout_calendar_event import workout_calendar_event
from custom_components.apple_health_exporter_for_ha.parse_sync_payload import parse_sync_payload
from custom_components.apple_health_exporter_for_ha.const import HEADER_SECRET


def test_extract_secret_from_header_and_bearer() -> None:
    """The secret can arrive as a dedicated header or a bearer token."""
    header_request = make_mocked_request("POST", "/", headers={HEADER_SECRET: " abc "})
    bearer_request = make_mocked_request("POST", "/", headers={"Authorization": "Bearer xyz"})
    empty_request = make_mocked_request("POST", "/")
    assert extract_webhook_secret(header_request) == "abc"
    assert extract_webhook_secret(bearer_request) == "xyz"
    assert extract_webhook_secret(empty_request) is None


def test_secret_matches_uses_compare() -> None:
    """Only the exact secret is accepted."""
    assert webhook_secret_matches("abc", "abc")
    assert not webhook_secret_matches("abc", "abd")
    assert not webhook_secret_matches(None, "abc")
    assert not webhook_secret_matches("abc", "")


def test_catalog_fallback_and_known_entries() -> None:
    """Known metrics keep device classes and unknown ids still get a sensor."""
    steps = catalog_entry_for("stepCount", "sumToday", "steps")
    unknown_sum = catalog_entry_for("customSum", "sumToday", "kcal")
    unknown_count = catalog_entry_for("customCount", "categoryCountToday", "count")
    unknown_latest = catalog_entry_for("customLatest", "latest", "bpm")
    audio = catalog_entry_for("environmentalAudioExposure", "latest", "dB")
    assert steps.has_sum
    assert unknown_sum.has_sum
    assert unknown_count.has_sum
    assert unknown_latest.has_mean
    assert audio.unit_class is None


def test_default_metrics_are_enabled_and_optional_metrics_are_not() -> None:
    """The common default set starts enabled; extra Health types stay optional."""
    assert metric_enabled_by_default("stepCount")
    assert metric_enabled_by_default("sleep")
    assert metric_enabled_by_default("vo2Max")
    assert not metric_enabled_by_default("headache")
    assert not metric_enabled_by_default("dietaryVitaminC")


def test_option_enables_optional_metrics_that_have_data() -> None:
    """The option starts extra metrics enabled only after a value has been synced."""
    from types import SimpleNamespace

    from custom_components.apple_health_exporter_for_ha.metric_sensor_starts_enabled import (
        metric_sensor_starts_enabled,
    )

    default_entry = SimpleNamespace(options={})
    enabled_entry = SimpleNamespace(options={"enable_sensors_with_data": True})
    assert metric_sensor_starts_enabled(default_entry, "stepCount")  # type: ignore[arg-type]
    assert not metric_sensor_starts_enabled(default_entry, "headache")  # type: ignore[arg-type]
    assert not metric_sensor_starts_enabled(enabled_entry, "headache")  # type: ignore[arg-type]
    assert metric_sensor_starts_enabled(enabled_entry, "headache", True)  # type: ignore[arg-type]


def test_webhook_lookup_returns_none() -> None:
    """Unknown webhook ids do not match a config entry."""
    from types import SimpleNamespace

    from custom_components.apple_health_exporter_for_ha.webhook_handler import _entry_for_webhook

    hass = SimpleNamespace(
        config_entries=SimpleNamespace(async_entries=lambda _domain: [])
    )
    assert _entry_for_webhook(hass, "missing") is None  # type: ignore[arg-type]


def test_workout_calendar_event_includes_source(sync_payload: dict) -> None:
    """Calendar events keep the workout source in the description."""
    workout = parse_sync_payload(sync_payload).workouts[0]
    event = workout_calendar_event(workout)
    assert "EGYM" in event.summary
    assert event.uid == "w1"
    no_energy = parse_sync_payload(
        {
            **sync_payload,
            "workouts": [{**sync_payload["workouts"][0], "energy_kcal": None}],
        }
    ).workouts[0]
    assert "energy unknown" in (workout_calendar_event(no_energy).description or "")
