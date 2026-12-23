"""Default metric ids for Apple Health sensors."""

from __future__ import annotations

DEFAULT_METRIC_IDS: frozenset[str] = frozenset(
    {
        "sleep",
        "stepCount",
        "distanceWalkingRunning",
        "flightsClimbed",
        "activeEnergyBurned",
        "basalEnergyBurned",
        "appleExerciseTime",
        "appleStandTime",
        "heartRate",
        "restingHeartRate",
        "walkingHeartRateAverage",
        "heartRateVariabilitySDNN",
        "oxygenSaturation",
        "respiratoryRate",
        "bodyMass",
        "bodyMassIndex",
        "height",
        "vo2Max",
    }
)

DEFAULT_SENSOR_ENABLEMENT_FLAG = "default_sensor_enablement_applied"
