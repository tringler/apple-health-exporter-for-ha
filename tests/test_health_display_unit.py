# File: test_health_display_unit.py
# Description: Tests that generic count and value units become the unit that matches each Health metric.

"""Health display unit tests."""

from __future__ import annotations

from custom_components.apple_health_exporter_for_ha.health_display_unit import health_display_unit
from custom_components.apple_health_exporter_for_ha.metric_catalog import catalog_entry_for


def test_quantity_counts_use_the_measured_noun() -> None:
    """HealthKit count quantities show the thing they count."""
    assert health_display_unit("swimmingStrokeCount", "sumToday", "count") == "strokes"
    assert health_display_unit("pushCount", "sumToday", "count") == "pushes"
    assert health_display_unit("inhalerUsage", "sumToday", "count") == "puffs"
    assert health_display_unit("numberOfTimesFallen", "sumToday", "count") == "falls"
    assert health_display_unit("numberOfAlcoholicBeverages", "sumToday", "count") == "drinks"
    assert health_display_unit("nikeFuel", "sumToday", "count") == "points"
    assert health_display_unit("uvExposure", "latest", "count") == "index"
    assert (
        health_display_unit("appleSleepingBreathingDisturbances", "latest", "count")
        == "events/h"
    )


def test_stand_hours_and_events_use_hours_or_events() -> None:
    """Stand hours are hours. Other category counts are events."""
    assert health_display_unit("appleStandHour", "categoryCountToday", "count") == "h"
    assert health_display_unit("highHeartRateEvent", "categoryCountToday", "count") == "events"
    assert health_display_unit("sleepApneaEvent", "categoryCountToday", "count") == "events"


def test_sample_counts_use_the_record_noun() -> None:
    """Sample-count sensors name the records they count."""
    assert health_display_unit("audiogram", "sampleCount", "count") == "audiograms"
    assert health_display_unit("electrocardiogram", "sampleCount", "count") == "ECGs"
    assert health_display_unit("heartbeatSeries", "sampleCount", "count") == "series"
    assert health_display_unit("workoutRoute", "sampleCount", "count") == "routes"
    assert health_display_unit("medicationDose", "sampleCount", "count") == "doses"
    assert health_display_unit("clinicalLabResult", "sampleCount", "count") == "records"


def test_enum_values_have_no_unit() -> None:
    """Profile and category enums are labels, not measurements."""
    assert health_display_unit("wheelchairUse", "characteristic", "value") == ""
    assert health_display_unit("bloodType", "characteristic", "value") == ""
    assert health_display_unit("sexualActivity", "categoryLatest", "value") == ""
    assert health_display_unit("headache", "categoryLatest", "value") == ""
    assert health_display_unit("activitySummary", "activitySummary", "count") == ""
    assert health_display_unit("biologicalSex", "characteristic", "value") == ""
    assert health_display_unit("dateOfBirth", "characteristic", "years") == "years"


def test_real_units_stay_unchanged() -> None:
    """Metrics that already have a real unit keep it."""
    assert health_display_unit("stepCount", "sumToday", "steps") == "steps"
    assert health_display_unit("heartRate", "latest", "bpm") == "bpm"
    assert health_display_unit("sleep", "sleepLastNight", "min") == "min"


def test_unknown_generic_units_use_aggregation_fallbacks() -> None:
    """Unknown ids still lose generic count and value units when the aggregation is clear."""
    assert health_display_unit("customEvent", "categoryCountToday", "count") == "events"
    assert health_display_unit("customRecords", "sampleCount", "count") == "records"
    assert health_display_unit("customSummary", "activitySummary", "count") == ""
    assert health_display_unit("customEnum", "categoryLatest", "value") == ""
    assert health_display_unit("customCount", "latest", "count") == "count"


def test_catalog_fallback_uses_the_display_unit() -> None:
    """Unknown sensors and statistics inherit the better unit."""
    stand_hours = catalog_entry_for("appleStandHour", "categoryCountToday", "count")
    wheelchair = catalog_entry_for("wheelchairUse", "characteristic", "value")
    age = catalog_entry_for("dateOfBirth", "characteristic", "")
    audiograms = catalog_entry_for("audiogram", "sampleCount", "count")
    strokes = catalog_entry_for("swimmingStrokeCount", "sumToday", "count")
    assert stand_hours.unit == "h"
    assert stand_hours.unit_class == "duration"
    assert wheelchair.unit is None
    assert age.unit == "years"
    assert audiograms.unit == "audiograms"
    assert strokes.unit == "strokes"
