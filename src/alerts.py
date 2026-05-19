"""
alerts.py – Dispatches emergency alerts to hospitals and ambulance services.

In production, replace _send_sms / _send_http_alert with real integrations:
  - Twilio SMS API
  - Hospital REST API endpoint
  - GSM modem AT commands for SMS without internet
"""

import json
import logging
from datetime import datetime
from src.detector import EmergencyEvent

logger = logging.getLogger(__name__)
logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")


# ── Contact registry (would come from a DB in production) ─────────────────────

EMERGENCY_CONTACTS = {
    "hospital_1": {
        "name":    "Government Medical College Hospital",
        "phone":   "+914952361100",
        "api_url": "https://gmch-kozhikode.example.com/api/emergency",
    },
    "ambulance": {
        "name":    "Kerala Emergency Ambulance (108)",
        "phone":   "108",
        "api_url": "https://108ambulance.example.com/api/alert",
    },
    "emergency_contact": {
        "name":    "Personal Emergency Contact",
        "phone":   "+919876543210",
        "api_url": None,
    },
}


# ── Alert payload ─────────────────────────────────────────────────────────────

def _build_payload(event: EmergencyEvent) -> dict:
    r = event.reading
    return {
        "alert_time":      datetime.now().isoformat(),
        "emergency_type":  event.emergency_type,
        "severity":        event.severity,
        "message":         event.message,
        "patient_vitals": {
            "heart_rate":    r.heart_rate,
            "blood_pressure": f"{r.systolic_bp}/{r.diastolic_bp}",
            "blood_oxygen":  r.blood_oxygen,
            "temperature":   r.temperature,
            "eeg_delta":     r.eeg_delta,
            "accelerometer": r.accelerometer_g,
        },
        "location": {
            "lat": r.location_lat,
            "lon": r.location_lon,
            "maps_url": f"https://maps.google.com/?q={r.location_lat},{r.location_lon}",
        },
        "device_id": "HELMET-001",
    }


# ── Transport layer (simulated) ───────────────────────────────────────────────

def _send_sms(phone: str, message: str):
    """Simulate SMS dispatch. Replace with Twilio or GSM modem in production."""
    logger.info(f"[SMS] → {phone}: {message}")


def _send_http_alert(api_url: str, payload: dict):
    """Simulate HTTP POST to hospital API. Replace with requests.post() in production."""
    logger.info(f"[HTTP] → {api_url}\n{json.dumps(payload, indent=2)}")


# ── Public API ────────────────────────────────────────────────────────────────

def dispatch(event: EmergencyEvent) -> list[str]:
    """
    Dispatch alerts to all relevant contacts based on severity.
    Returns a list of dispatch log messages.
    """
    payload = _build_payload(event)
    logs    = []

    sms_body = (
        f"🚨 HELMET ALERT [{event.severity.upper()}]\n"
        f"Type: {event.emergency_type}\n"
        f"{event.message}\n"
        f"Location: {payload['location']['maps_url']}"
    )

    # Always alert personal emergency contact
    ec = EMERGENCY_CONTACTS["emergency_contact"]
    _send_sms(ec["phone"], sms_body)
    logs.append(f"SMS sent to {ec['name']} ({ec['phone']})")

    # Critical → also alert hospital + ambulance
    if event.severity == "critical":
        for key in ["hospital_1", "ambulance"]:
            contact = EMERGENCY_CONTACTS[key]
            _send_sms(contact["phone"], sms_body)
            if contact["api_url"]:
                _send_http_alert(contact["api_url"], payload)
            logs.append(f"Alert dispatched to {contact['name']}")

    return logs
