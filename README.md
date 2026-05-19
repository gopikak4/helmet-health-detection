# 🪖 Helmet Health Detection System
> **Silver Award – Ideathon**

A wearable smart helmet embedded with a health-monitoring chip capable of detecting emergencies such as **seizures**, **abnormal blood pressure**, **low oxygen**, and **impacts** in real time — with automated alert dispatch to nearby hospitals and ambulance services.

---

## Features

| Module | Description |
|--------|-------------|
| **Sensors** | Simulates heart rate, BP, SpO2, EEG, temperature, accelerometer, GPS |
| **Detector** | Rule-based emergency detection engine (AHA / WHO thresholds) |
| **Alerts** | Automated dispatch via SMS + REST API to hospital, ambulance, personal contact |
| **Monitor** | Continuous real-time polling loop with color-coded terminal UI |

---

## Quick Start

```bash
pip install -r requirements.txt

# Normal monitoring loop
python main.py

# Force an emergency scenario (for demo/testing)
python main.py --emergency

# Custom polling interval
python main.py --interval 2
```

---

## Emergency Types Detected

| Type | Trigger |
|------|---------|
| Seizure | EEG delta power > 1.5 |
| Hypertension | Systolic BP > 160 mmHg |
| Low Oxygen | SpO2 < 93% |
| Impact / Fall | Accelerometer > 2.5 g |
| Tachycardia | Heart rate > 120 BPM |

---

## Hardware Integration (Production)

Replace the simulation stubs in `src/sensors.py` with:
- **BLE UART reads** from the onboard health chip
- **ADC reads** from pressure / EEG sensors
- Replace SMS stub in `src/alerts.py` with **Twilio API** or **GSM AT commands**

---

## Project Structure

```
helmet_health_detection/
├── main.py              # Monitoring loop entry point
├── requirements.txt
├── src/
│   ├── sensors.py       # Sensor simulation / hardware interface
│   ├── detector.py      # Emergency detection engine
│   └── alerts.py        # Alert dispatch (SMS + REST)
└── docs/
```
