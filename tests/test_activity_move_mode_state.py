# File: test_activity_move_mode_state.py
# Description: Tests readable Activity Move Mode labels for Home Assistant.

"""Activity Move Mode display tests."""

from __future__ import annotations

from custom_components.apple_health_exporter_for_ha.activity_move_mode_state import (
    ACTIVITY_MOVE_MODE_OPTIONS,
    activity_move_mode_state,
)


def test_activity_move_mode_state_maps_healthkit_enums() -> None:
    """Raw HealthKit move modes become readable labels."""
    assert activity_move_mode_state(1.0) == "Active Energy"
    assert activity_move_mode_state(2.0) == "Move Time"


def test_activity_move_mode_state_keeps_unknown_values_visible() -> None:
    """An unexpected move mode stays visible instead of disappearing."""
    assert activity_move_mode_state(9.0) == "Unknown"


def test_activity_move_mode_options_match_sensor_states() -> None:
    """The enum sensor options include every displayed move mode label."""
    assert ACTIVITY_MOVE_MODE_OPTIONS == ["Active Energy", "Move Time", "Unknown"]
