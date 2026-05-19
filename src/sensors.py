"""
sensors.py – Simulates real-time health sensor data from the smart helmet.

In production, replace the random generators with actual hardware reads:
  - BLE / UART reads from the health-monitoring chip
  - ADC readings from pressure and EEG sensors
"""

import random
import time
from dataclasses import dataclass, field
from datetime import datetime


@dataclass
class SensorReading:
    timestamp:          str
    heart_rate:         int     # BPM
    systolic_bp:        int     # mmHg
    diastolic_bp:       int     # mmHg
    blood_oxygen:       float   # SpO2 %
    eeg_delta:          float   # EEG delta-band power (seizure indicator)
    temperature:        float   # °C – core body temp
    accelerometer_g:    float   # g-force (fall / impact detection)
    location_lat:       float
    location_lon:       float
    alerts:             list = field(default_factory=list)


class HelmetSensors:
    """
    Simulates the smart helmet's onboard health sensor chip.

    Normal ranges used for simulation:
        heart_rate       : 60–100 BPM
        systolic_bp      : 90–120 mmHg
        diastolic_bp     : 60–80  mmHg
        blood_oxygen     : 95–100 %
        eeg_delta        : 0.1–0.5 (normal), >1.5 = seizure risk
        temperature      : 36.1–37.2 °C
        accelerometer_g  : 0.0–0.3 g (normal), >2.5 = impact
    """

    def __init__(self, simulate_emergency: bool = False):
        self.simulate_emergency = simulate_emergency
        # Base location (Kozhikode, Kerala, India)
        self._lat = 11.2588
        self._lon = 75.7804

    def read(self) -> SensorReading:
        if self.simulate_emergency:
            return self._emergency_reading()
        return self._normal_reading()

    def _normal_reading(self) -> SensorReading:
        # Drift location slightly
        self._lat += random.uniform(-0.0001, 0.0001)
        self._lon += random.uniform(-0.0001, 0.0001)
        return SensorReading(
            timestamp       = datetime.now().isoformat(),
            heart_rate      = random.randint(65, 95),
            systolic_bp     = random.randint(110, 125),
            diastolic_bp    = random.randint(70, 82),
            blood_oxygen    = round(random.uniform(97.0, 99.5), 1),
            eeg_delta       = round(random.uniform(0.1, 0.5), 3),
            temperature     = round(random.uniform(36.2, 37.1), 1),
            accelerometer_g = round(random.uniform(0.0, 0.3), 2),
            location_lat    = round(self._lat, 6),
            location_lon    = round(self._lon, 6),
        )

    def _emergency_reading(self) -> SensorReading:
        scenario = random.choice(["seizure", "hypertension", "impact", "low_oxygen"])
        r = self._normal_reading()
        if scenario == "seizure":
            r.eeg_delta       = round(random.uniform(1.8, 3.0), 3)
            r.heart_rate      = random.randint(130, 180)
        elif scenario == "hypertension":
            r.systolic_bp     = random.randint(160, 200)
            r.diastolic_bp    = random.randint(100, 120)
        elif scenario == "impact":
            r.accelerometer_g = round(random.uniform(3.0, 8.0), 2)
        elif scenario == "low_oxygen":
            r.blood_oxygen    = round(random.uniform(85.0, 92.0), 1)
        return r
