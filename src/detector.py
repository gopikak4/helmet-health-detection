"""
detector.py – Rule-based emergency detection engine.

Thresholds are derived from established medical guidelines:
  - AHA guidelines for blood pressure
  - WHO SpO2 thresholds
  - EEG delta-band power for seizure detection
  - Accelerometer G-force for impact detection
"""

from dataclasses import dataclass
from src.sensors import SensorReading


@dataclass
class EmergencyEvent:
    emergency_type: str      # "seizure" | "hypertension" | "impact" | "low_oxygen" | "tachycardia"
    severity:       str      # "warning" | "critical"
    message:        str
    reading:        SensorReading


# ── Medical thresholds ────────────────────────────────────────────────────────

THRESHOLDS = {
    "heart_rate":       {"warning": (101, 120), "critical": (121, 999)},
    "systolic_bp":      {"warning": (131, 159), "critical": (160, 999)},
    "diastolic_bp":     {"warning": (81,  99),  "critical": (100, 999)},
    "blood_oxygen":     {"warning": (93,  94),  "critical": (0,   92)},   # below threshold
    "eeg_delta":        {"warning": (1.0, 1.4), "critical": (1.5, 999)},  # above threshold
    "accelerometer_g":  {"warning": (2.0, 2.4), "critical": (2.5, 999)},  # above threshold
}


def _in_range(value: float, low: float, high: float) -> bool:
    return low <= value <= high


def detect(reading: SensorReading) -> list[EmergencyEvent]:
    """Return a list of detected emergency events (empty = all clear)."""
    events: list[EmergencyEvent] = []

    # Seizure detection (EEG delta power spike)
    for sev, (lo, hi) in THRESHOLDS["eeg_delta"].items():
        if _in_range(reading.eeg_delta, lo, hi):
            events.append(EmergencyEvent(
                emergency_type="seizure",
                severity=sev,
                message=f"Seizure risk detected – EEG delta power {reading.eeg_delta:.2f}",
                reading=reading,
            ))
            break

    # Blood pressure
    for sev, (lo, hi) in THRESHOLDS["systolic_bp"].items():
        if _in_range(reading.systolic_bp, lo, hi):
            events.append(EmergencyEvent(
                emergency_type="hypertension",
                severity=sev,
                message=f"High blood pressure {reading.systolic_bp}/{reading.diastolic_bp} mmHg",
                reading=reading,
            ))
            break

    # Low blood oxygen
    for sev, (lo, hi) in THRESHOLDS["blood_oxygen"].items():
        if _in_range(reading.blood_oxygen, lo, hi):
            events.append(EmergencyEvent(
                emergency_type="low_oxygen",
                severity=sev,
                message=f"Low SpO2 {reading.blood_oxygen}%",
                reading=reading,
            ))
            break

    # Impact / fall
    for sev, (lo, hi) in THRESHOLDS["accelerometer_g"].items():
        if _in_range(reading.accelerometer_g, lo, hi):
            events.append(EmergencyEvent(
                emergency_type="impact",
                severity=sev,
                message=f"Impact/fall detected – {reading.accelerometer_g}g",
                reading=reading,
            ))
            break

    # Tachycardia
    for sev, (lo, hi) in THRESHOLDS["heart_rate"].items():
        if _in_range(reading.heart_rate, lo, hi):
            events.append(EmergencyEvent(
                emergency_type="tachycardia",
                severity=sev,
                message=f"Elevated heart rate {reading.heart_rate} BPM",
                reading=reading,
            ))
            break

    return events
