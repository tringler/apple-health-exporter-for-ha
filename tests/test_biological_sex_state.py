# File: test_biological_sex_state.py
# Description: Tests readable Biological Sex labels for Home Assistant.

"""Biological Sex display tests."""

from __future__ import annotations

from custom_components.apple_health_exporter_for_ha.biological_sex_state import (
    BIOLOGICAL_SEX_OPTIONS,
    biological_sex_state,
)


def test_biological_sex_state_maps_healthkit_enums() -> None:
    """Raw HealthKit biological sex values become readable labels."""
    assert biological_sex_state(1.0) == "Female"
    assert biological_sex_state(2.0) == "Male"
    assert biological_sex_state(3.0) == "Other"


def test_biological_sex_state_keeps_unknown_values_visible() -> None:
    """An unexpected biological sex value stays visible instead of disappearing."""
    assert biological_sex_state(9.0) == "Unknown"


def test_biological_sex_options_match_sensor_states() -> None:
    """The enum sensor options include every displayed biological sex label."""
    assert BIOLOGICAL_SEX_OPTIONS == ["Female", "Male", "Other", "Unknown"]
