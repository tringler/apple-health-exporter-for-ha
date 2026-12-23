# File: conftest.py
# Description: Shared fixtures for Apple Health integration tests.

"""Shared pytest fixtures."""

from __future__ import annotations

from collections.abc import Generator
from datetime import UTC, datetime
from typing import Any
from unittest.mock import patch

import pytest
from pytest_homeassistant.common import MockConfigEntry

from custom_components.apple_health_exporter_for_ha.const import CONF_SECRET, DOMAIN
from custom_components.apple_health_exporter_for_ha.pending_setup_store import reset_pending_setups
from homeassistant.const import CONF_NAME, CONF_WEBHOOK_ID
from homeassistant.core import HomeAssistant


@pytest.fixture(autouse=True)
def _isolate_pending_setups() -> Generator[None]:
    """Keep unfinished setup webhooks from leaking into the next test."""
    reset_pending_setups()
    yield
    reset_pending_setups()


@pytest.fixture
def webhook_id() -> str:
    """Return a stable webhook id for tests."""
    return "a" * 64


@pytest.fixture
def secret() -> str:
    """Return a stable webhook secret for tests."""
    return "test-secret"


@pytest.fixture
def mock_config_entry(webhook_id: str, secret: str) -> MockConfigEntry:
    """Return a config entry with webhook credentials."""
    return MockConfigEntry(
        domain=DOMAIN,
        title="Apple Health",
        unique_id=webhook_id,
        data={
            CONF_NAME: "Apple Health",
            CONF_WEBHOOK_ID: webhook_id,
            CONF_SECRET: secret,
        },
    )


@pytest.fixture
def sync_payload() -> dict[str, Any]:
    """Return a valid sync payload with one metric and two workouts."""
    return {
        "schema_version": 1,
        "kind": "sync",
        "device": {
            "id": "iphone-1",
            "name": "Tom iPhone",
            "model": "iPhone",
            "sw_version": "0.2.0",
        },
        "synced_at": datetime.now(UTC).isoformat(),
        "metrics": [
            {
                "id": "stepCount",
                "name": "Steps",
                "value": 1200,
                "unit": "steps",
                "aggregation": "sumToday",
            },
            {
                "id": "heartRate",
                "name": "Heart Rate",
                "value": 72,
                "unit": "bpm",
                "aggregation": "latest",
            },
        ],
        "workouts": [
            {
                "uuid": "w1",
                "activity": "traditional_strength_training",
                "source": "EGYM",
                "start": "2026-12-20T10:00:00+00:00",
                "end": "2026-12-20T10:08:00+00:00",
                "duration_min": 8,
                "energy_kcal": 462,
            },
            {
                "uuid": "w2",
                "activity": "running",
                "source": "Watch",
                "start": "2026-12-21T07:00:00+00:00",
                "end": "2026-12-21T07:30:00+00:00",
                "duration_min": 30,
                "energy_kcal": 280,
            },
        ],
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
            },
            {
                "id": "heartRate",
                "unit": "bpm",
                "aggregation": "latest",
                "points": [
                    {
                        "start": "2026-12-20T10:00:00+00:00",
                        "mean": 70,
                        "min": 60,
                        "max": 90,
                        "state": 70,
                    }
                ],
            },
        ],
    }


@pytest.fixture
def mock_generate_url() -> Generator[None]:
    """Keep webhook URL generation independent of Home Assistant network config."""
    with patch(
        "custom_components.apple_health_exporter_for_ha.config_flow.webhook.async_generate_url",
        return_value="http://homeassistant.local:8123/api/webhook/generated",
    ):
        yield
