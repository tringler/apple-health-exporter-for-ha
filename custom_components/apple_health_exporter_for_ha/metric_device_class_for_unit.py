"""Home Assistant device classes for Apple Health measurement units."""

from __future__ import annotations

from homeassistant.components.sensor import SensorDeviceClass

_DEVICE_CLASS_BY_UNIT = {
    "°C": SensorDeviceClass.TEMPERATURE,
    "m": SensorDeviceClass.DISTANCE,
    "cm": SensorDeviceClass.DISTANCE,
    "m/s": SensorDeviceClass.SPEED,
    "dB": SensorDeviceClass.SOUND_PRESSURE,
    "W": SensorDeviceClass.POWER,
    "kcal": SensorDeviceClass.ENERGY,
    "min": SensorDeviceClass.DURATION,
    "h": SensorDeviceClass.DURATION,
    "mL": SensorDeviceClass.VOLUME,
    "ml": SensorDeviceClass.VOLUME,
    "L": SensorDeviceClass.VOLUME,
    "mmHg": SensorDeviceClass.PRESSURE,
}


def metric_device_class_for_unit(unit: str) -> SensorDeviceClass | None:
    """Return the device class that matches a measurement unit."""
    return _DEVICE_CLASS_BY_UNIT.get(unit)
