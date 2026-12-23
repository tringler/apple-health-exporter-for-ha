"""Display units for Apple Health metrics."""

from __future__ import annotations

_METRIC_UNITS: dict[str, str] = {
    "swimmingStrokeCount": "strokes",
    "pushCount": "pushes",
    "inhalerUsage": "puffs",
    "numberOfTimesFallen": "falls",
    "numberOfAlcoholicBeverages": "drinks",
    "nikeFuel": "points",
    "uvExposure": "index",
    "appleSleepingBreathingDisturbances": "events/h",
    "appleStandHour": "h",
    "lowCardioFitnessEvent": "events",
    "environmentalAudioExposureEvent": "events",
    "headphoneAudioExposureEvent": "events",
    "audioExposureEvent": "events",
    "lowHeartRateEvent": "events",
    "highHeartRateEvent": "events",
    "irregularHeartRhythmEvent": "events",
    "appleWalkingSteadinessEvent": "events",
    "hypertensionEvent": "events",
    "sleepApneaEvent": "events",
    "audiogram": "audiograms",
    "electrocardiogram": "ECGs",
    "workoutRoute": "routes",
    "heartbeatSeries": "series",
    "visionPrescription": "prescriptions",
    "cdaDocument": "documents",
    "medicationDose": "doses",
    "userAnnotatedMedication": "medications",
    "foodCorrelation": "entries",
    "bloodPressureCorrelation": "readings",
    "clinicalAllergy": "records",
    "clinicalNote": "records",
    "clinicalCondition": "records",
    "clinicalCoverage": "records",
    "clinicalImmunization": "records",
    "clinicalLabResult": "records",
    "clinicalMedication": "records",
    "clinicalProcedure": "records",
    "clinicalVitalSign": "records",
    "activitySummary": "",
    "activityMoveMode": "",
    "biologicalSex": "",
    "bloodType": "",
    "fitzpatrickSkinType": "",
    "wheelchairUse": "",
    "sexualActivity": "",
    "dateOfBirth": "years",
    "referenceSex": "",
}


def health_display_unit(metric_id: str, aggregation: str, unit: str) -> str:
    """Return the Home Assistant unit for one Health metric."""
    mapped = _METRIC_UNITS.get(metric_id)
    if mapped is not None:
        return mapped
    if unit == "value" or aggregation in {"characteristic", "categoryLatest"}:
        return ""
    if unit != "count":
        return unit
    if aggregation == "categoryCountToday":
        return "events"
    if aggregation == "sampleCount":
        return "records"
    if aggregation == "activitySummary":
        return ""
    return unit
