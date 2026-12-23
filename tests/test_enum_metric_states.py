# File: test_enum_metric_states.py
# Description: Tests readable labels for Apple Health category and characteristic enums.

"""Enum metric state tests."""

from __future__ import annotations

from custom_components.apple_health_exporter_for_ha.metric_native_value import (
    metric_native_value,
)
from custom_components.apple_health_exporter_for_ha.metric_sensor_options import (
    metric_sensor_options,
)
from custom_components.apple_health_exporter_for_ha.selectable_metric_catalog import (
    SELECTABLE_METRICS,
)
from custom_components.apple_health_exporter_for_ha.selectable_metric_sensor_ids import (
    selectable_metric_sensor_ids,
)
from custom_components.apple_health_exporter_for_ha.sync_models import MetricSample


def _sample(metric_id: str, value: float, aggregation: str) -> MetricSample:
    """Return one metric sample for enum label tests."""
    return MetricSample(
        id=metric_id,
        name=metric_id,
        value=value,
        unit="",
        aggregation=aggregation,
        measured_at=None,
    )


def test_symptom_and_profile_enums_use_readable_labels() -> None:
    """Category and characteristic enums are labels, not raw HealthKit numbers."""
    assert metric_native_value(_sample("headache", 2.0, "categoryLatest")) == "Mild"
    assert metric_native_value(_sample("headache", 1.0, "categoryLatest")) == "Not Present"
    assert metric_native_value(_sample("moodChanges", 0.0, "categoryLatest")) == "Present"
    assert metric_native_value(_sample("appetiteChanges", 3.0, "categoryLatest")) == (
        "Increased"
    )
    assert metric_native_value(_sample("bloodType", 1.0, "characteristic")) == "A+"
    assert metric_native_value(_sample("fitzpatrickSkinType", 3.0, "characteristic")) == (
        "III"
    )
    assert metric_native_value(_sample("pregnancy", 0.0, "categoryLatest")) == "Present"
    assert metric_native_value(_sample("ovulationTestResult", 2.0, "categoryLatest")) == (
        "Luteinizing Hormone Surge"
    )
    assert metric_native_value(_sample("cervicalMucusQuality", 5.0, "categoryLatest")) == (
        "Egg White"
    )
    assert metric_native_value(_sample("contraceptive", 4.0, "categoryLatest")) == (
        "Intrauterine Device"
    )
    assert metric_native_value(_sample("pregnancyTestResult", 2.0, "categoryLatest")) == (
        "Positive"
    )
    assert metric_native_value(_sample("progesteroneTestResult", 1.0, "categoryLatest")) == (
        "Negative"
    )
    assert metric_native_value(_sample("bleedingDuringPregnancy", 3.0, "categoryLatest")) == (
        "Medium"
    )
    assert metric_native_value(_sample("menopausalState", 2.0, "categoryLatest")) == (
        "Perimenopause"
    )
    assert metric_native_value(_sample("referenceSex", 1.0, "characteristic")) == "Female"
    assert metric_native_value(_sample("activityMoveMode", 2.0, "characteristic")) == (
        "Move Time"
    )
    assert metric_native_value(_sample("biologicalSex", 1.0, "characteristic")) == "Female"
    assert metric_native_value(_sample("wheelchairUse", 2.0, "characteristic")) == "Yes"
    assert metric_native_value(_sample("headache", 9.0, "categoryLatest")) == "Unknown"


def test_enum_metrics_expose_sensor_options() -> None:
    """Readable enum sensors list their possible labels."""
    headache_options = metric_sensor_options("headache")
    blood_type_options = metric_sensor_options("bloodType")
    assert headache_options is not None
    assert "Mild" in headache_options
    assert blood_type_options is not None
    assert "A+" in blood_type_options
    assert metric_sensor_options("stepCount") is None
    assert metric_sensor_options("dateOfBirth") is None


def test_every_category_sensor_has_enum_options() -> None:
    """Every categoryLatest catalog sensor exposes readable labels."""
    for metric_id in selectable_metric_sensor_ids():
        aggregation = SELECTABLE_METRICS[metric_id][1]
        if aggregation != "categoryLatest":
            continue
        options = metric_sensor_options(metric_id)
        assert options is not None
        assert "Unknown" in options
