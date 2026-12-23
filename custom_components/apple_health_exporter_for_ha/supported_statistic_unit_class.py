"""Recorder unit-class helper for Apple Health history import."""

from __future__ import annotations

from homeassistant.components.recorder.statistics import UNIT_CLASS_TO_UNIT_CONVERTER


def supported_statistic_unit_class(unit_class: str | None) -> str | None:
    """Return a recorder unit class only when Home Assistant supports conversion.

    Sound pressure and other classes without a statistics converter must be None.
    """
    if not unit_class:
        return None
    if unit_class in UNIT_CLASS_TO_UNIT_CONVERTER:
        return unit_class
    return None
