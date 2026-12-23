# File: test_sleep_hours.py
# Description: Tests conversion of last-night sleep minutes into hours.

"""Sleep hours conversion tests."""

from __future__ import annotations

from custom_components.apple_health_exporter_for_ha.sleep_hours import sleep_hours


def test_sleep_hours_converts_minutes() -> None:
    """Sleep minutes become hours with two decimal places."""
    assert sleep_hours(316.16) == 5.27
    assert sleep_hours(60) == 1.0
    assert sleep_hours(90) == 1.5
