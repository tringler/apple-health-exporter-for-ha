"""HealthKit enum families for Apple Health metric sensors."""

from __future__ import annotations

_SYMPTOM_SEVERITY_IDS = frozenset(
    {
        "abdominalCramps",
        "acne",
        "bladderIncontinence",
        "bloating",
        "breastPain",
        "chestTightnessOrPain",
        "chills",
        "constipation",
        "coughing",
        "diarrhea",
        "dizziness",
        "drySkin",
        "fainting",
        "fatigue",
        "fever",
        "generalizedBodyAche",
        "hairLoss",
        "headache",
        "heartburn",
        "hotFlashes",
        "lossOfSmell",
        "lossOfTaste",
        "lowerBackPain",
        "memoryLapse",
        "nausea",
        "nightSweats",
        "pelvicPain",
        "rapidPoundingOrFlutteringHeartbeat",
        "runnyNose",
        "shortnessOfBreath",
        "sinusCongestion",
        "skippedHeartbeat",
        "soreThroat",
        "vaginalDryness",
        "vomiting",
        "wheezing",
    }
)

_CATEGORY_PRESENT_IDS = frozenset(
    {
        "infrequentMenstrualCycles",
        "intermenstrualBleeding",
        "irregularMenstrualCycles",
        "lactation",
        "persistentIntermenstrualBleeding",
        "pregnancy",
        "prolongedMenstrualPeriods",
    }
)

_METRIC_ENUM_KINDS = {
    "activityMoveMode": "activity_move_mode",
    "appetiteChanges": "appetite_changes",
    "biologicalSex": "biological_sex",
    "bleedingAfterMenopause": "vaginal_bleeding",
    "bleedingAfterPregnancy": "vaginal_bleeding",
    "bleedingDuringPregnancy": "vaginal_bleeding",
    "bloodType": "blood_type",
    "cervicalMucusQuality": "cervical_mucus_quality",
    "contraceptive": "contraceptive",
    "fitzpatrickSkinType": "fitzpatrick_skin_type",
    "menopausalState": "menopausal_state",
    "moodChanges": "category_presence",
    "ovulationTestResult": "ovulation_test_result",
    "pregnancyTestResult": "pregnancy_test_result",
    "progesteroneTestResult": "progesterone_test_result",
    "referenceSex": "reference_sex",
    "sleepChanges": "category_presence",
    "wheelchairUse": "wheelchair_use",
}


def metric_enum_kind(metric_id: str) -> str | None:
    """Return the HealthKit enum family for a metric, or None when it is numeric."""
    if metric_id in _SYMPTOM_SEVERITY_IDS:
        return "symptom_severity"
    if metric_id in _CATEGORY_PRESENT_IDS:
        return "category_present"
    return _METRIC_ENUM_KINDS.get(metric_id)
