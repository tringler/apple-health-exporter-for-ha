# File: test_parse_sexual_activity.py
# Description: Tests parsing of sexual activity samples from an iPhone sync payload.

"""Sexual activity payload parser tests."""

from __future__ import annotations

import pytest

from custom_components.apple_health_exporter_for_ha.parse_sync_payload import PayloadError, parse_sync_payload


def test_parse_omitted_sexual_activity_is_empty(sync_payload: dict) -> None:
    """Older app builds can omit sexual activity samples."""
    payload = parse_sync_payload(sync_payload)
    assert payload.sexual_activity == ()


def test_parse_sexual_activity_samples(sync_payload: dict) -> None:
    """Sexual activity samples keep timing and optional protection metadata."""
    sync_payload["sexual_activity"] = [
        {
            "uuid": "sa-1",
            "start": "2026-12-20T21:00:00+00:00",
            "end": "2026-12-20T21:00:00+00:00",
            "protection_used": True,
        },
        {
            "uuid": "sa-2",
            "start": "2026-12-22T22:15:00+00:00",
            "end": "2026-12-22T22:40:00+00:00",
        },
    ]
    payload = parse_sync_payload(sync_payload)
    assert len(payload.sexual_activity) == 2
    assert payload.sexual_activity[0].uuid == "sa-1"
    assert payload.sexual_activity[0].protection_used is True
    assert payload.sexual_activity[1].protection_used is None

    sync_payload["sexual_activity"] = [
        {
            "uuid": "sa-3",
            "start": "2026-12-22T22:40:00+00:00",
            "end": "2026-12-22T22:15:00+00:00",
        }
    ]
    swapped = parse_sync_payload(sync_payload)
    assert swapped.sexual_activity[0].end == swapped.sexual_activity[0].start


def test_parse_rejects_invalid_sexual_activity(sync_payload: dict) -> None:
    """Broken sexual activity samples fail loudly."""
    with pytest.raises(PayloadError):
        parse_sync_payload({**sync_payload, "sexual_activity": ["bad"]})
    with pytest.raises(PayloadError):
        parse_sync_payload(
            {
                **sync_payload,
                "sexual_activity": [
                    {
                        "uuid": "sa-1",
                        "start": "2026-12-20T21:00:00+00:00",
                        "end": "2026-12-20T21:00:00+00:00",
                        "protection_used": "yes",
                    }
                ],
            }
        )
