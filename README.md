# BBC micro:bit Projects

MicroPython projects for the BBC micro:bit, from a first "hello" program to a
weather station that graphs its readings on a Raspberry Pi.

![micro:bit weather station dashboard in Grafana](weather_station/micro_to_pi/media/micro_bit_weather_station_grafana_screenshot.png)

## Projects

| Project | What it does | Extra hardware |
|---|---|---|
| [`hello`](hello) | Scrolls `micro:bit` across the LED matrix. A quick check that a board and your tools work. | None |
| [`weather_station/solo_micro`](weather_station/solo_micro) | Reads temperature, humidity and pressure from a BME280 sensor and shows them on the LEDs. | BME280 sensor |
| [`weather_station/micro_to_pi`](weather_station/micro_to_pi) | Sends the same readings over USB to a Raspberry Pi, which stores them in InfluxDB and graphs them in Grafana. | BME280 sensor, Raspberry Pi |

Each project has its own README with components, wiring and setup steps. They build
on each other, so working through them in this order is easiest.

## Components

| Part | Used by |
|---|---|
| **BBC micro:bit V2** (V1 also works) | All projects |
| Micro-USB data cable | All projects |
| **GY-BME280-3.3 sensor module** | Weather station |
| **KEYESTUDIO micro:bit expansion board** (optional) | Weather station, to reach pins P19 and P20 |
| **Raspberry Pi** with Docker | `micro_to_pi` |

## Getting started

### 1. Flash MicroPython onto the micro:bit (one-time)

Connect the micro:bit over USB; it appears as a drive called **MICROBIT**. Open
<https://python.microbit.org> and use **Send to micro:bit**.

> Flashing new firmware erases every file stored on the micro:bit.

### 2. Install the PC tools

```powershell
pip install microfs
```

### 3. Copy a project to the micro:bit

```powershell
cd hello
ufs put main.py
```

Press the **reset** button on the back of the micro:bit. Each project README lists
which files to copy.

## Repository layout

```
hello/                     first program
weather_station/
  solo_micro/              BME280 station with LED display
  micro_to_pi/             BME280 station -> Raspberry Pi -> InfluxDB -> Grafana
.vscode/settings.json      editor autocomplete for the micro:bit module
.gitattributes             keeps LF line endings so scripts run on Linux and macOS
```

## Notes

- **Editor autocomplete:** VS Code needs the micro:bit stubs to understand
  `from microbit import *`. See
  [`weather_station/solo_micro`](weather_station/solo_micro#optional-editor-autocomplete-in-vs-code)
  for setup. `.vscode/settings.json` holds an absolute path to the stubs folder;
  change it to wherever you cloned them.
- **Line endings:** all text files use LF in every checkout (see `.gitattributes`), so
  `pi_setup.sh` and the Python scripts run unchanged on the Raspberry Pi.
