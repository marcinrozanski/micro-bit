#!/usr/bin/env python3
"""micro:bit (MicroPython, USB serial) -> InfluxDB 1.x

Usage:  python3 bridge.py [serial port]   (port optional; default = auto-detect micro:bit)
Needs:  pyserial and requests (both ship with Raspberry Pi OS; in a venv: pip install pyserial requests)
"""
import sys
import time

import requests
import serial
from serial.tools import list_ports

MICROBIT_VID = 0x0D28  # Arm DAPLink interface chip on every micro:bit
BAUD = 115200

INFLUX = "http://localhost:8086"
DB = "microbit"


def wait_for_influx():
    while True:
        try:
            r = requests.post(f"{INFLUX}/query", params={"q": f"CREATE DATABASE {DB}"}, timeout=5)
            r.raise_for_status()
            return
        except requests.RequestException as e:
            print("InfluxDB not ready:", e)
            time.sleep(5)


def parse(line):
    """'lounge,23.45,45.2,1013.25' -> (id, temp, hum, press). Raises ValueError if bad."""
    sid, t, h, p = line.split(",")
    if not sid.isalnum():
        raise ValueError("bad sensor id")
    t, h, p = float(t), float(h), float(p)
    if not (-40 <= t <= 85 and 0 <= h <= 100 and 300 <= p <= 1100):
        raise ValueError("reading out of range")
    return sid, t, h, p


def push(sid, t, h, p):
    # No timestamp: InfluxDB stamps it on arrival (keep the Pi's clock synced).
    body = f"bme280,sensor={sid} temperature={t},humidity={h},pressure={p}"
    r = requests.post(f"{INFLUX}/write", params={"db": DB}, data=body, timeout=3)
    r.raise_for_status()


def handle_line(line):
    if line.startswith("#"):  # status/error messages from the micro:bit
        print("micro:bit says:", line)
        return
    try:
        reading = parse(line)
    except ValueError:
        print("skipped:", line)
        return
    try:
        push(*reading)
        print("stored:", line)
    except requests.RequestException as e:
        print("write failed:", e)


def find_port(port):
    if port:
        return port
    for p in list_ports.comports():
        if p.vid == MICROBIT_VID:
            return p.device
    return None


_missing_logged = False


def run_once(port_arg):
    global _missing_logged
    port = find_port(port_arg)
    if port is None:
        if not _missing_logged:  # log once, not every 3 s while unplugged
            print("micro:bit not found, waiting for it to be plugged in...")
            _missing_logged = True
        return
    _missing_logged = False
    with serial.Serial(port, BAUD, timeout=30) as ser:
        print("connected to", port)
        ser.reset_input_buffer()  # drop any half line from before we opened
        while True:
            raw = ser.readline()
            if not raw:
                continue  # no data within timeout; keep waiting
            line = raw.decode("utf-8", "ignore").strip()
            if line:
                handle_line(line)


def main():
    port_arg = sys.argv[1] if len(sys.argv) > 1 else None
    wait_for_influx()
    while True:
        try:
            run_once(port_arg)
        except (serial.SerialException, OSError) as e:  # unplugged, port busy, ...
            print("serial error:", e)
        time.sleep(3)


if __name__ == "__main__":
    main()
