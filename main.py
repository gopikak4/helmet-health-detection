"""
main.py – Smart Helmet Health Monitor
Continuously reads sensor data, detects emergencies, and dispatches alerts.

Usage:
    python main.py                    # normal simulation
    python main.py --emergency        # force emergency scenario
    python main.py --interval 2       # read every 2 seconds
"""

import argparse
import time
import sys
from src.sensors import HelmetSensors
from src.detector import detect
from src.alerts import dispatch

COLORS = {
    "green":  "\033[92m",
    "yellow": "\033[93m",
    "red":    "\033[91m",
    "reset":  "\033[0m",
    "bold":   "\033[1m",
}


def color(text: str, c: str) -> str:
    return f"{COLORS.get(c, '')}{text}{COLORS['reset']}"


def print_reading(reading):
    print("\n" + "─" * 55)
    print(color(f"  📡 Sensor Reading  [{reading.timestamp}]", "bold"))
    print("─" * 55)
    print(f"  Heart Rate      : {reading.heart_rate} BPM")
    print(f"  Blood Pressure  : {reading.systolic_bp}/{reading.diastolic_bp} mmHg")
    print(f"  SpO2            : {reading.blood_oxygen}%")
    print(f"  EEG Delta       : {reading.eeg_delta}")
    print(f"  Temperature     : {reading.temperature} °C")
    print(f"  Accelerometer   : {reading.accelerometer_g} g")
    print(f"  Location        : {reading.location_lat}, {reading.location_lon}")


def print_event(event, logs):
    sev_color = "red" if event.severity == "critical" else "yellow"
    icon      = "🚨" if event.severity == "critical" else "⚠️ "
    print(color(f"\n  {icon}  EMERGENCY DETECTED: {event.emergency_type.upper()} [{event.severity}]", sev_color))
    print(color(f"     {event.message}", sev_color))
    for log in logs:
        print(f"     → {log}")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--emergency", action="store_true", help="Simulate emergency scenario")
    parser.add_argument("--interval",  type=float, default=3.0, help="Polling interval in seconds")
    parser.add_argument("--cycles",    type=int,   default=0,   help="Number of cycles (0 = infinite)")
    args = parser.parse_args()

    print(color("\n  🪖  Smart Helmet Health Monitoring System", "bold"))
    print(color("  Monitoring started. Press Ctrl+C to stop.\n", "green"))

    sensors = HelmetSensors(simulate_emergency=args.emergency)
    cycle   = 0

    try:
        while True:
            cycle += 1
            if args.cycles and cycle > args.cycles:
                break

            reading = sensors.read()
            print_reading(reading)

            events = detect(reading)
            if events:
                for event in events:
                    logs = dispatch(event)
                    print_event(event, logs)
            else:
                print(color("  ✅  All vitals normal", "green"))

            time.sleep(args.interval)

    except KeyboardInterrupt:
        print("\n\n  Monitoring stopped.")
        sys.exit(0)


if __name__ == "__main__":
    main()
