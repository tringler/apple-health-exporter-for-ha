"""Sensor metadata for Apple Health metrics."""

from __future__ import annotations

from dataclasses import dataclass

from homeassistant.components.sensor import SensorDeviceClass, SensorStateClass
from homeassistant.const import (
    PERCENTAGE,
    UnitOfBloodGlucoseConcentration,
    UnitOfEnergy,
    UnitOfLength,
    UnitOfMass,
    UnitOfPressure,
    UnitOfSoundPressure,
    UnitOfSpeed,
    UnitOfTemperature,
    UnitOfTime,
    UnitOfVolume,
)


@dataclass(frozen=True, slots=True)
class MetricCatalogEntry:
    """Home Assistant metadata for one Health metric or derived sensor."""

    translation_key: str
    device_class: SensorDeviceClass | None
    state_class: SensorStateClass | None
    unit: str | None
    unit_class: str | None
    icon: str
    has_sum: bool
    has_mean: bool


def catalog_entry_for(metric_id: str, aggregation: str, unit: str) -> MetricCatalogEntry:
    """Return catalog metadata, falling back to a generic measurement sensor.

    Generic count and value units are replaced with the unit that matches the metric.
    """
    known = METRIC_CATALOG.get(metric_id)
    if known is not None:
        return known
    from .generic_metric_catalog_entry import generic_metric_catalog_entry

    return generic_metric_catalog_entry(metric_id, aggregation, unit)


def unit_class_for(unit: str) -> str | None:
    """Map a unit string to a Home Assistant unit conversion class."""
    mapping = {
        "kg": "mass",
        "g": "mass",
        "mg": "mass",
        "mcg": "mass",
        "m": "distance",
        "cm": "distance",
        "kcal": "energy",
        "°C": "temperature",
        "m/s": "speed",
        "ml": "volume",
        "mL": "volume",
        "L": "volume",
        "min": "duration",
        "h": "duration",
        "mg/dL": "blood_glucose_concentration",
        "W": "power",
    }
    return mapping.get(unit)


def _sum_today(
    translation_key: str,
    unit: str,
    icon: str,
    device_class: SensorDeviceClass | None = None,
    unit_class: str | None = None,
) -> MetricCatalogEntry:
    """Build metadata for a daily total sensor."""
    return MetricCatalogEntry(
        translation_key=translation_key,
        device_class=device_class,
        state_class=SensorStateClass.TOTAL,
        unit=unit,
        unit_class=unit_class if unit_class is not None else unit_class_for(unit),
        icon=icon,
        has_sum=True,
        has_mean=False,
    )


def _latest(
    translation_key: str,
    unit: str | None,
    icon: str,
    device_class: SensorDeviceClass | None = None,
    unit_class: str | None = None,
) -> MetricCatalogEntry:
    """Build metadata for a latest-reading sensor."""
    return MetricCatalogEntry(
        translation_key=translation_key,
        device_class=device_class,
        state_class=SensorStateClass.MEASUREMENT,
        unit=unit,
        unit_class=unit_class if unit_class is not None else unit_class_for(unit or ""),
        icon=icon,
        has_sum=False,
        has_mean=True,
    )


METRIC_CATALOG: dict[str, MetricCatalogEntry] = {
    "stepCount": _sum_today("steps", "steps", "mdi:walk"),
    "distanceWalkingRunning": _sum_today(
        "walking_running_distance",
        UnitOfLength.METERS,
        "mdi:map-marker-distance",
        SensorDeviceClass.DISTANCE,
        "distance",
    ),
    "distanceCycling": _sum_today(
        "cycling_distance",
        UnitOfLength.METERS,
        "mdi:bike",
        SensorDeviceClass.DISTANCE,
        "distance",
    ),
    "distanceSwimming": _sum_today(
        "swimming_distance",
        UnitOfLength.METERS,
        "mdi:swim",
        SensorDeviceClass.DISTANCE,
        "distance",
    ),
    "distanceWheelchair": _sum_today(
        "wheelchair_distance",
        UnitOfLength.METERS,
        "mdi:wheelchair",
        SensorDeviceClass.DISTANCE,
        "distance",
    ),
    "flightsClimbed": _sum_today("flights_climbed", "floors", "mdi:stairs"),
    "activeEnergyBurned": _sum_today(
        "active_energy",
        UnitOfEnergy.KILO_CALORIE,
        "mdi:fire",
        SensorDeviceClass.ENERGY,
        "energy",
    ),
    "basalEnergyBurned": _sum_today(
        "resting_energy",
        UnitOfEnergy.KILO_CALORIE,
        "mdi:fire",
        SensorDeviceClass.ENERGY,
        "energy",
    ),
    "appleExerciseTime": _sum_today(
        "exercise_time", UnitOfTime.MINUTES, "mdi:timer", SensorDeviceClass.DURATION, "duration"
    ),
    "appleStandTime": _sum_today(
        "stand_time", UnitOfTime.MINUTES, "mdi:human-handsup", SensorDeviceClass.DURATION, "duration"
    ),
    "appleMoveTime": _sum_today(
        "move_time", UnitOfTime.MINUTES, "mdi:run", SensorDeviceClass.DURATION, "duration"
    ),
    "swimmingStrokeCount": _sum_today("swimming_strokes", "strokes", "mdi:swim"),
    "pushCount": _sum_today("push_count", "pushes", "mdi:wheelchair"),
    "vo2Max": _latest("vo2_max", "ml/kg/min", "mdi:lungs"),
    "bodyMass": _latest("weight", UnitOfMass.KILOGRAMS, "mdi:weight-kilogram", SensorDeviceClass.WEIGHT, "mass"),
    "bodyMassIndex": _latest("body_mass_index", "BMI", "mdi:human"),
    "bodyFatPercentage": _latest("body_fat", PERCENTAGE, "mdi:percent"),
    "leanBodyMass": _latest(
        "lean_body_mass", UnitOfMass.KILOGRAMS, "mdi:weight-kilogram", SensorDeviceClass.WEIGHT, "mass"
    ),
    "height": _latest("height", UnitOfLength.CENTIMETERS, "mdi:human-male-height", SensorDeviceClass.DISTANCE, "distance"),
    "waistCircumference": _latest(
        "waist_circumference", UnitOfLength.CENTIMETERS, "mdi:tape-measure", SensorDeviceClass.DISTANCE, "distance"
    ),
    "heartRate": _latest("heart_rate", "bpm", "mdi:heart-pulse"),
    "restingHeartRate": _latest("resting_heart_rate", "bpm", "mdi:heart"),
    "walkingHeartRateAverage": _latest("walking_heart_rate", "bpm", "mdi:heart-pulse"),
    "heartRateVariabilitySDNN": _latest("heart_rate_variability", UnitOfTime.MILLISECONDS, "mdi:heart-flash"),
    "heartRateRecoveryOneMinute": _latest("heart_rate_recovery", "bpm", "mdi:heart-minus"),
    "atrialFibrillationBurden": _latest("afib_burden", PERCENTAGE, "mdi:heart-cog"),
    "oxygenSaturation": _latest("blood_oxygen", PERCENTAGE, "mdi:water-percent"),
    "respiratoryRate": _latest("respiratory_rate", "breaths/min", "mdi:lungs"),
    "bodyTemperature": _latest(
        "body_temperature",
        UnitOfTemperature.CELSIUS,
        "mdi:thermometer",
        SensorDeviceClass.TEMPERATURE,
        "temperature",
    ),
    "basalBodyTemperature": _latest(
        "basal_body_temperature",
        UnitOfTemperature.CELSIUS,
        "mdi:thermometer",
        SensorDeviceClass.TEMPERATURE,
        "temperature",
    ),
    "appleSleepingWristTemperature": _latest(
        "sleeping_wrist_temperature",
        UnitOfTemperature.CELSIUS,
        "mdi:thermometer",
        SensorDeviceClass.TEMPERATURE,
        "temperature",
    ),
    "bloodPressureSystolic": _latest("blood_pressure_systolic", UnitOfPressure.MMHG, "mdi:blood-bag"),
    "bloodPressureDiastolic": _latest("blood_pressure_diastolic", UnitOfPressure.MMHG, "mdi:blood-bag"),
    "bloodGlucose": _latest(
        "blood_glucose",
        UnitOfBloodGlucoseConcentration.MILLIGRAMS_PER_DECILITER,
        "mdi:diabetes",
        SensorDeviceClass.BLOOD_GLUCOSE_CONCENTRATION,
        "blood_glucose_concentration",
    ),
    "dietaryWater": _sum_today(
        "water", UnitOfVolume.MILLILITERS, "mdi:cup-water", SensorDeviceClass.VOLUME, "volume"
    ),
    "dietaryEnergyConsumed": _sum_today(
        "dietary_energy",
        UnitOfEnergy.KILO_CALORIE,
        "mdi:food-apple",
        SensorDeviceClass.ENERGY,
        "energy",
    ),
    "dietaryProtein": _sum_today("protein", UnitOfMass.GRAMS, "mdi:food-steak", unit_class="mass"),
    "dietaryCarbohydrates": _sum_today("carbohydrates", UnitOfMass.GRAMS, "mdi:bread-slice", unit_class="mass"),
    "dietaryFatTotal": _sum_today("fat", UnitOfMass.GRAMS, "mdi:oil", unit_class="mass"),
    "dietarySugar": _sum_today("sugar", UnitOfMass.GRAMS, "mdi:cube-outline", unit_class="mass"),
    "dietaryFiber": _sum_today("fiber", UnitOfMass.GRAMS, "mdi:barley", unit_class="mass"),
    "dietaryCaffeine": _sum_today("caffeine", "mg", "mdi:coffee", unit_class="mass"),
    "dietarySodium": _sum_today("sodium", "mg", "mdi:shaker", unit_class="mass"),
    "walkingSpeed": _latest(
        "walking_speed",
        UnitOfSpeed.METERS_PER_SECOND,
        "mdi:walk",
        SensorDeviceClass.SPEED,
        "speed",
    ),
    "walkingStepLength": _latest(
        "walking_step_length", UnitOfLength.CENTIMETERS, "mdi:shoe-print", SensorDeviceClass.DISTANCE, "distance"
    ),
    "walkingAsymmetryPercentage": _latest("walking_asymmetry", PERCENTAGE, "mdi:walk"),
    "walkingDoubleSupportPercentage": _latest("double_support", PERCENTAGE, "mdi:walk"),
    "appleWalkingSteadiness": _latest("walking_steadiness", PERCENTAGE, "mdi:walk"),
    "stairAscentSpeed": _latest(
        "stair_ascent_speed",
        UnitOfSpeed.METERS_PER_SECOND,
        "mdi:stairs-up",
        SensorDeviceClass.SPEED,
        "speed",
    ),
    "stairDescentSpeed": _latest(
        "stair_descent_speed",
        UnitOfSpeed.METERS_PER_SECOND,
        "mdi:stairs-down",
        SensorDeviceClass.SPEED,
        "speed",
    ),
    "sixMinuteWalkTestDistance": _latest(
        "six_minute_walk",
        UnitOfLength.METERS,
        "mdi:walk",
        SensorDeviceClass.DISTANCE,
        "distance",
    ),
    "timeInDaylight": _sum_today(
        "time_in_daylight", UnitOfTime.MINUTES, "mdi:white-balance-sunny", SensorDeviceClass.DURATION, "duration"
    ),
    "environmentalAudioExposure": _latest(
        "environmental_audio",
        UnitOfSoundPressure.DECIBEL,
        "mdi:ear-hearing",
        SensorDeviceClass.SOUND_PRESSURE,
    ),
    "headphoneAudioExposure": _latest(
        "headphone_audio",
        UnitOfSoundPressure.DECIBEL,
        "mdi:headphones",
        SensorDeviceClass.SOUND_PRESSURE,
    ),
    "sleep": MetricCatalogEntry(
        translation_key="sleep",
        device_class=SensorDeviceClass.DURATION,
        state_class=SensorStateClass.MEASUREMENT,
        unit=UnitOfTime.MINUTES,
        unit_class="duration",
        icon="mdi:sleep",
        has_sum=False,
        has_mean=True,
    ),
    "sleep_core_minutes": MetricCatalogEntry(
        translation_key="sleep_core_minutes",
        device_class=SensorDeviceClass.DURATION,
        state_class=SensorStateClass.MEASUREMENT,
        unit=UnitOfTime.MINUTES,
        unit_class="duration",
        icon="mdi:sleep",
        has_sum=False,
        has_mean=True,
    ),
    "sleep_deep_minutes": MetricCatalogEntry(
        translation_key="sleep_deep_minutes",
        device_class=SensorDeviceClass.DURATION,
        state_class=SensorStateClass.MEASUREMENT,
        unit=UnitOfTime.MINUTES,
        unit_class="duration",
        icon="mdi:sleep",
        has_sum=False,
        has_mean=True,
    ),
    "sleep_rem_minutes": MetricCatalogEntry(
        translation_key="sleep_rem_minutes",
        device_class=SensorDeviceClass.DURATION,
        state_class=SensorStateClass.MEASUREMENT,
        unit=UnitOfTime.MINUTES,
        unit_class="duration",
        icon="mdi:sleep",
        has_sum=False,
        has_mean=True,
    ),
    "sleep_awake_minutes": MetricCatalogEntry(
        translation_key="sleep_awake_minutes",
        device_class=SensorDeviceClass.DURATION,
        state_class=SensorStateClass.MEASUREMENT,
        unit=UnitOfTime.MINUTES,
        unit_class="duration",
        icon="mdi:sleep-off",
        has_sum=False,
        has_mean=True,
    ),
    "sleep_score": MetricCatalogEntry(
        translation_key="sleep_score",
        device_class=None,
        state_class=SensorStateClass.MEASUREMENT,
        unit=None,
        unit_class=None,
        icon="mdi:bed-clock",
        has_sum=False,
        has_mean=True,
    ),
    "activitySummary": MetricCatalogEntry(
        translation_key="activity_rings",
        device_class=None,
        state_class=None,
        unit=None,
        unit_class=None,
        icon="mdi:circle-multiple",
        has_sum=False,
        has_mean=False,
    ),
    "activityMoveMode": MetricCatalogEntry(
        translation_key="activity_move_mode",
        device_class=SensorDeviceClass.ENUM,
        state_class=None,
        unit=None,
        unit_class=None,
        icon="mdi:fire",
        has_sum=False,
        has_mean=False,
    ),
    "biologicalSex": MetricCatalogEntry(
        translation_key="biological_sex",
        device_class=SensorDeviceClass.ENUM,
        state_class=None,
        unit=None,
        unit_class=None,
        icon="mdi:human-male-female",
        has_sum=False,
        has_mean=False,
    ),
    "wheelchairUse": MetricCatalogEntry(
        translation_key="wheelchair_use",
        device_class=SensorDeviceClass.ENUM,
        state_class=None,
        unit=None,
        unit_class=None,
        icon="mdi:wheelchair",
        has_sum=False,
        has_mean=False,
    ),
}

LAST_WORKOUT = MetricCatalogEntry(
    translation_key="last_workout",
    device_class=None,
    state_class=None,
    unit=None,
    unit_class=None,
    icon="mdi:dumbbell",
    has_sum=False,
    has_mean=False,
)
LAST_WORKOUT_DURATION = MetricCatalogEntry(
    translation_key="last_workout_duration",
    device_class=SensorDeviceClass.DURATION,
    state_class=SensorStateClass.MEASUREMENT,
    unit=UnitOfTime.MINUTES,
    unit_class="duration",
    icon="mdi:timer-outline",
    has_sum=False,
    has_mean=False,
)
LAST_WORKOUT_ENERGY = MetricCatalogEntry(
    translation_key="last_workout_energy",
    device_class=SensorDeviceClass.ENERGY,
    state_class=SensorStateClass.TOTAL,
    unit=UnitOfEnergy.KILO_CALORIE,
    unit_class="energy",
    icon="mdi:fire",
    has_sum=False,
    has_mean=False,
)
WORKOUT_COUNT = MetricCatalogEntry(
    translation_key="workout_count",
    device_class=None,
    state_class=SensorStateClass.MEASUREMENT,
    unit="workouts",
    unit_class=None,
    icon="mdi:counter",
    has_sum=False,
    has_mean=False,
)
LAST_SEXUAL_ACTIVITY = MetricCatalogEntry(
    translation_key="last_sexual_activity",
    device_class=SensorDeviceClass.TIMESTAMP,
    state_class=None,
    unit=None,
    unit_class=None,
    icon="mdi:heart",
    has_sum=False,
    has_mean=False,
)
LAST_SEXUAL_ACTIVITY_DURATION = MetricCatalogEntry(
    translation_key="last_sexual_activity_duration",
    device_class=SensorDeviceClass.DURATION,
    state_class=SensorStateClass.MEASUREMENT,
    unit=UnitOfTime.MINUTES,
    unit_class="duration",
    icon="mdi:timer-outline",
    has_sum=False,
    has_mean=False,
)
LAST_SYNC = MetricCatalogEntry(
    translation_key="last_sync",
    device_class=SensorDeviceClass.TIMESTAMP,
    state_class=None,
    unit=None,
    unit_class=None,
    icon="mdi:sync",
    has_sum=False,
    has_mean=False,
)
LAST_SYNC_DETAILS = MetricCatalogEntry(
    translation_key="last_sync_details",
    device_class=None,
    state_class=None,
    unit=None,
    unit_class=None,
    icon="mdi:clipboard-list-outline",
    has_sum=False,
    has_mean=False,
)
SLEEP_HOURS = MetricCatalogEntry(
    translation_key="sleep_hours",
    device_class=SensorDeviceClass.DURATION,
    state_class=SensorStateClass.MEASUREMENT,
    unit=UnitOfTime.HOURS,
    unit_class="duration",
    icon="mdi:sleep",
    has_sum=False,
    has_mean=True,
)
SLEEP_CORE_MINUTES = MetricCatalogEntry(
    translation_key="sleep_core_minutes",
    device_class=SensorDeviceClass.DURATION,
    state_class=SensorStateClass.MEASUREMENT,
    unit=UnitOfTime.MINUTES,
    unit_class="duration",
    icon="mdi:sleep",
    has_sum=False,
    has_mean=True,
)
SLEEP_DEEP_MINUTES = MetricCatalogEntry(
    translation_key="sleep_deep_minutes",
    device_class=SensorDeviceClass.DURATION,
    state_class=SensorStateClass.MEASUREMENT,
    unit=UnitOfTime.MINUTES,
    unit_class="duration",
    icon="mdi:sleep",
    has_sum=False,
    has_mean=True,
)
SLEEP_REM_MINUTES = MetricCatalogEntry(
    translation_key="sleep_rem_minutes",
    device_class=SensorDeviceClass.DURATION,
    state_class=SensorStateClass.MEASUREMENT,
    unit=UnitOfTime.MINUTES,
    unit_class="duration",
    icon="mdi:sleep",
    has_sum=False,
    has_mean=True,
)
SLEEP_AWAKE_MINUTES = MetricCatalogEntry(
    translation_key="sleep_awake_minutes",
    device_class=SensorDeviceClass.DURATION,
    state_class=SensorStateClass.MEASUREMENT,
    unit=UnitOfTime.MINUTES,
    unit_class="duration",
    icon="mdi:sleep-off",
    has_sum=False,
    has_mean=True,
)
SLEEP_SCORE = MetricCatalogEntry(
    translation_key="sleep_score",
    device_class=None,
    state_class=SensorStateClass.MEASUREMENT,
    unit=None,
    unit_class=None,
    icon="mdi:bed-clock",
    has_sum=False,
    has_mean=True,
)
MOVE_RING = MetricCatalogEntry(
    translation_key="move_ring",
    device_class=None,
    state_class=SensorStateClass.MEASUREMENT,
    unit=None,
    unit_class=None,
    icon="mdi:fire",
    has_sum=False,
    has_mean=True,
)
EXERCISE_RING = MetricCatalogEntry(
    translation_key="exercise_ring",
    device_class=SensorDeviceClass.DURATION,
    state_class=SensorStateClass.MEASUREMENT,
    unit=UnitOfTime.MINUTES,
    unit_class="duration",
    icon="mdi:timer",
    has_sum=False,
    has_mean=True,
)
STAND_RING = MetricCatalogEntry(
    translation_key="stand_ring",
    device_class=SensorDeviceClass.DURATION,
    state_class=SensorStateClass.MEASUREMENT,
    unit=UnitOfTime.HOURS,
    unit_class="duration",
    icon="mdi:human-handsup",
    has_sum=False,
    has_mean=True,
)
MOVE_RING_PERCENT = MetricCatalogEntry(
    translation_key="move_ring_percent",
    device_class=None,
    state_class=SensorStateClass.MEASUREMENT,
    unit=PERCENTAGE,
    unit_class=None,
    icon="mdi:fire",
    has_sum=False,
    has_mean=True,
)
EXERCISE_RING_PERCENT = MetricCatalogEntry(
    translation_key="exercise_ring_percent",
    device_class=None,
    state_class=SensorStateClass.MEASUREMENT,
    unit=PERCENTAGE,
    unit_class=None,
    icon="mdi:timer",
    has_sum=False,
    has_mean=True,
)
STAND_RING_PERCENT = MetricCatalogEntry(
    translation_key="stand_ring_percent",
    device_class=None,
    state_class=SensorStateClass.MEASUREMENT,
    unit=PERCENTAGE,
    unit_class=None,
    icon="mdi:human-handsup",
    has_sum=False,
    has_mean=True,
)
