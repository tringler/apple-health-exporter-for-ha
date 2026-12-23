# File: test_parse_sync_payload.py
# Description: Unit tests for Apple Health webhook payload parsing.

"""Payload parser tests."""

from __future__ import annotations

import pytest

from custom_components.apple_health_exporter_for_ha.parse_sync_payload import PayloadError, parse_sync_payload


def test_parse_omitted_lists() -> None:
    """Omitted metric, workout, and history lists become empty tuples."""
    payload = parse_sync_payload(
        {
            "schema_version": 1,
            "kind": "sync",
            "device": {"id": "iphone-1", "name": "Tom iPhone"},
            "synced_at": "2026-12-21T12:00:00+00:00",
        }
    )
    assert payload.metrics == ()
    assert payload.workouts == ()
    assert payload.history == ()


def test_parse_ping() -> None:
    """A ping payload can omit the device for older app builds."""
    payload = parse_sync_payload({"schema_version": 1, "kind": "ping"})
    assert payload.kind == "ping"
    assert payload.device is None


def test_parse_ping_with_device() -> None:
    """A setup ping carries the iPhone device id."""
    payload = parse_sync_payload(
        {
            "schema_version": 1,
            "kind": "ping",
            "device": {"id": "iphone-1", "model": "iPhone", "sw_version": "1.0.0"},
        }
    )
    assert payload.device is not None
    assert payload.device.id == "iphone-1"


def test_parse_empty_device_name() -> None:
    """An omitted device name stays empty. The setup title names the device."""
    payload = parse_sync_payload(
        {
            "schema_version": 1,
            "kind": "sync",
            "device": {"id": "iphone-1"},
            "synced_at": "2026-12-21T12:00:00+00:00",
        }
    )
    assert payload.device is not None
    assert payload.device.name == ""


def test_parse_sync(sync_payload: dict) -> None:
    """A full sync payload becomes typed models."""
    payload = parse_sync_payload(sync_payload)
    assert payload.device is not None
    assert payload.device.id == "iphone-1"
    assert len(payload.metrics) == 2
    assert len(payload.workouts) == 2
    assert payload.history[0].points[0].sum == 400


def test_parse_rejects_invalid_payloads() -> None:
    """Invalid bodies fail loudly."""
    with pytest.raises(PayloadError):
        parse_sync_payload([])
    with pytest.raises(PayloadError):
        parse_sync_payload({"schema_version": 2, "kind": "ping"})
    with pytest.raises(PayloadError):
        parse_sync_payload({"schema_version": 1, "kind": "other"})
    with pytest.raises(PayloadError):
        parse_sync_payload({"schema_version": 1, "kind": "sync"})
    with pytest.raises(PayloadError):
        parse_sync_payload(
            {
                "schema_version": 1,
                "kind": "sync",
                "device": {"id": "x", "name": "n"},
                "synced_at": "not-a-date",
                "metrics": [],
                "workouts": [],
                "history": [],
            }
        )


def test_parse_optional_and_type_errors(sync_payload: dict) -> None:
    """Optional fields and wrong types are handled explicitly."""
    sync_payload["metrics"][0]["measured_at"] = "2026-12-21T12:00:00"
    sync_payload["workouts"][0]["energy_kcal"] = None
    sync_payload["history"][0]["points"][0]["min"] = 1
    payload = parse_sync_payload(sync_payload)
    assert payload.metrics[0].measured_at is not None
    assert payload.workouts[0].energy_kcal is None

    with pytest.raises(PayloadError):
        parse_sync_payload({**sync_payload, "metrics": {}})
    with pytest.raises(PayloadError):
        parse_sync_payload({**sync_payload, "metrics": ["bad"]})
    with pytest.raises(PayloadError):
        parse_sync_payload({**sync_payload, "workouts": ["bad"]})
    with pytest.raises(PayloadError):
        parse_sync_payload({**sync_payload, "history": ["bad"]})
    with pytest.raises(PayloadError):
        parse_sync_payload({**sync_payload, "history": [{"id": "x", "aggregation": "latest", "points": ["bad"]}]})
    with pytest.raises(PayloadError):
        parse_sync_payload({**sync_payload, "device": {"id": "", "name": "n"}})
    with pytest.raises(PayloadError):
        parse_sync_payload({**sync_payload, "metrics": [{"id": "x", "name": "n", "value": True, "aggregation": "latest"}]})
    with pytest.raises(PayloadError):
        parse_sync_payload({**sync_payload, "device": {"id": "x", "name": "n", "model": 1}})
    with pytest.raises(PayloadError):
        parse_sync_payload({**sync_payload, "synced_at": ""})
