# File: test_parse_sleep_summary.py
# Description: Unit tests for sleep summary parsing from webhook payloads.

"""Sleep summary parser tests."""

from __future__ import annotations

import pytest

from custom_components.apple_health_exporter_for_ha.parse_sleep_summary import (
    parse_sleep_summary,
)
from custom_components.apple_health_exporter_for_ha.parse_sync_payload import (
    PayloadError,
    parse_sync_payload,
)


def test_parse_sleep_summary() -> None:
    """A complete sleep summary is parsed into typed models."""
    raw = {
        "night_start": "2026-12-23T18:00:00+00:00",
        "night_end": "2026-12-24T18:00:00+00:00",
        "core_minutes": 240,
        "deep_minutes": 90,
        "rem_minutes": 110,
        "awake_minutes": 15,
        "segments": [
            {
                "start": "2026-12-23T22:00:00+00:00",
                "end": "2026-12-23T23:30:00+00:00",
                "phase": "core",
            },
            {
                "start": "2026-12-23T23:30:00+00:00",
                "end": "2026-12-24T00:30:00+00:00",
                "phase": "deep",
            },
            {
                "start": "2026-12-24T05:00:00+00:00",
                "end": "2026-12-24T06:00:00+00:00",
                "phase": "rem",
            },
            {
                "start": "2026-12-24T06:00:00+00:00",
                "end": "2026-12-24T06:15:00+00:00",
                "phase": "awake",
            },
        ],
    }
    summary = parse_sleep_summary(raw)
    assert summary.core_minutes == 240
    assert summary.deep_minutes == 90
    assert summary.rem_minutes == 110
    assert summary.awake_minutes == 15
    assert len(summary.segments) == 4
    assert summary.segments[0].phase == "core"
    assert summary.segments[1].phase == "deep"
    assert summary.segments[2].phase == "rem"
    assert summary.segments[3].phase == "awake"


def test_parse_sleep_summary_without_segments() -> None:
    """A sleep summary without segments is still parsed."""
    raw = {
        "night_start": "2026-12-23T18:00:00+00:00",
        "night_end": "2026-12-24T18:00:00+00:00",
        "core_minutes": 240,
        "deep_minutes": 90,
        "rem_minutes": 110,
        "awake_minutes": 15,
    }
    summary = parse_sleep_summary(raw)
    assert summary.segments == ()


def test_parse_rejects_invalid_phase() -> None:
    """An invalid phase label fails loudly."""
    raw = {
        "night_start": "2026-12-23T18:00:00+00:00",
        "night_end": "2026-12-24T18:00:00+00:00",
        "core_minutes": 240,
        "deep_minutes": 90,
        "rem_minutes": 110,
        "awake_minutes": 15,
        "segments": [
            {
                "start": "2026-12-23T22:00:00+00:00",
                "end": "2026-12-23T23:30:00+00:00",
                "phase": "invalid",
            }
        ],
    }
    with pytest.raises(PayloadError):
        parse_sleep_summary(raw)


def test_parse_sync_payload_with_sleep(sync_payload: dict) -> None:
    """A sync payload with a sleep section is parsed correctly."""
    sync_payload["sleep"] = {
        "night_start": "2026-12-23T18:00:00+00:00",
        "night_end": "2026-12-24T18:00:00+00:00",
        "core_minutes": 240,
        "deep_minutes": 90,
        "rem_minutes": 110,
        "awake_minutes": 15,
        "segments": [],
    }
    payload = parse_sync_payload(sync_payload)
    assert payload.sleep is not None
    assert payload.sleep.core_minutes == 240
    assert payload.sleep.deep_minutes == 90


def test_parse_sync_payload_without_sleep(sync_payload: dict) -> None:
    """A sync payload without sleep has sleep=None."""
    payload = parse_sync_payload(sync_payload)
    assert payload.sleep is None
