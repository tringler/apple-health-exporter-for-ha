# File: test_wheelchair_use_state.py
# Description: Tests readable Wheelchair Use labels for Home Assistant.

"""Wheelchair Use display tests."""

from __future__ import annotations

from custom_components.apple_health_exporter_for_ha.wheelchair_use_state import (
    WHEELCHAIR_USE_OPTIONS,
    wheelchair_use_state,
)


def test_wheelchair_use_state_maps_healthkit_enums() -> None:
    """Raw HealthKit wheelchair use values become readable labels."""
    assert wheelchair_use_state(1.0) == "No"
    assert wheelchair_use_state(2.0) == "Yes"


def test_wheelchair_use_state_keeps_unknown_values_visible() -> None:
    """An unexpected wheelchair use value stays visible instead of disappearing."""
    assert wheelchair_use_state(9.0) == "Unknown"


def test_wheelchair_use_options_match_sensor_states() -> None:
    """The enum sensor options include every displayed wheelchair use label."""
    assert WHEELCHAIR_USE_OPTIONS == ["No", "Yes", "Unknown"]
