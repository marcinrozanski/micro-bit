# micro:bit Weather Station → Raspberry Pi → Grafana

A BBC micro:bit reads temperature, humidity and air pressure from a BME280 sensor
and sends them over the USB cable to a Raspberry Pi. The Pi stores them in InfluxDB
and shows them in Grafana. The micro:bit still shows the values on its LED matrix.

The micro:bit side reuses the working driver from [`../solo_micro`](../solo_micro),
so the readings are identical to the stand-alone station.

## Components

| Part | Notes |
|---|---|
| **BBC micro:bit V2** (or V1) | Running MicroPython. |
| **GY-BME280-3.3 sensor module** | Same sensor and wiring as `solo_micro`. A BMP280 has no humidity and won't work. |
| **KEYESTUDIO expansion board** (optional) | Breaks out P19 and P20 to header pins. |
| **Raspberry Pi** | Tested on a Pi 4 running Raspberry Pi OS / Debian 13 (trixie). |
| Micro-USB cable | Data cable, not charge-only. Powers the micro:bit and carries the readings to the Pi. |

## Wiring

| GY-BME280 pin | micro:bit pin |
|---|---|
| VIN (VCC) | **3V** (3.3 V only) |
| GND | **GND** |
| SCL | **P19** |
| SDA | **P20** |

Keep the sensor a few centimetres from the board, because the micro:bit runs warm and
skews the temperature reading. See [`../solo_micro`](../solo_micro#wiring) for wiring on the Keyestudio shield.

## How it works

```
BME280 ──I²C──► micro:bit ──USB serial──► Raspberry Pi ──► InfluxDB ──► Grafana
              (main.py)                 (bridge.py)
```

1. Every 10 seconds the micro:bit reads the sensor and prints one line over USB,
   for example `lounge,20.41,53.6,1013.15`. It then shows the values on the LEDs.
2. On the Pi, `bridge.py` finds the micro:bit by its USB ID, checks each line and
   writes it to InfluxDB.
3. Grafana reads InfluxDB and draws the dashboard.

## Files

| File | Where it goes | Purpose |
|---|---|---|
| `main.py` | micro:bit | Reads the BME280 every 10 s, prints one CSV line over USB, shows the values on the LEDs. |
| `bme280_microbit.py` | micro:bit | The BME280 driver (copy of the fixed one in `solo_micro`). |
| `bridge.py` | Pi | Reads the micro:bit's serial port and writes to InfluxDB. |
| `docker-compose.yml` | Pi | InfluxDB 1.8 and Grafana. |
| `grafana/` | Pi | Auto-provisioned InfluxDB data source and dashboard. |
| `pi_setup.sh` | Pi | One-time root setup: Docker, containers, venv and boot service. |

## Setup and flashing

### 1. Flash MicroPython onto the micro:bit (one-time)

Connect the micro:bit to your PC over USB; it appears as a drive called **MICROBIT**.
Open <https://python.microbit.org> and use **Send to micro:bit**. This installs the
MicroPython firmware.

> Flashing new firmware erases every file stored on the micro:bit.

### 2. Install the PC tools

```powershell
pip install microfs
```

### 3. Copy the program to the micro:bit

Edit `SENSOR_ID` in `main.py` first if you want a different name (letters and digits only).

```powershell
ufs put bme280_microbit.py
ufs put main.py
ufs ls          # should list: main.py  bme280_microbit.py
```

Press the **reset** button on the back. To check it works, open the serial port at
115200 baud: a line like `lounge,20.41,53.6,1013.15` should appear every 10 seconds.
Close the serial monitor before using `ufs` again, because only one program can hold the port.

### 4. Set up the Pi

Copy this folder to `~/microbit-grafana/pi` on the Pi, then run:

```bash
cd ~/microbit-grafana/pi
sudo bash pi_setup.sh
```

The script:
- installs Docker (`docker.io`, `docker-compose`);
- adds you to the `docker` and `dialout` groups;
- creates the `~/mb` venv with `pyserial` and `requests`;
- starts InfluxDB and Grafana;
- installs and starts the `microbit-bridge` systemd service, which also starts on boot.

If you already run Grafana on the Pi, delete the `grafana` service from
`docker-compose.yml` first, because both would use port 3000.

### 5. Plug the micro:bit into the Pi

Use any USB port. The bridge finds it automatically and starts storing readings:

```bash
journalctl -u microbit-bridge -f
# connected to /dev/ttyACM0
# stored: lounge,20.41,53.6,1013.15
```

Unplugging is fine: the bridge waits and reconnects when the micro:bit comes back.
To pin a port, add it to `ExecStart` in the service, for example `bridge.py /dev/ttyACM0`.

## Grafana

Open `http://<pi-address>:3000`. The default login is `admin` / `admin`, and Grafana
asks you to change it. The **InfluxDB-microbit** data source and the
**micro:bit weather station** dashboard are already set up. The dashboard shows
current values and graphs for temperature (°C), humidity (%H) and pressure (hPa).

![micro:bit weather station dashboard in Grafana: current temperature, humidity and pressure, with 6-hour graphs for each](media/micro_bit_weather_station_grafana_screenshot.png)

For your own panels, use InfluxQL against the database `microbit`:

```
SELECT mean("temperature") FROM "bme280" WHERE $timeFilter GROUP BY time($__interval), "sensor" fill(null)
```

## Updating a running setup

| Changed | Do |
|---|---|
| `main.py` | Plug the micro:bit into a PC, `ufs put main.py`, press reset. |
| `bridge.py` | Copy it to the Pi, then `sudo systemctl restart microbit-bridge`. |
| `docker-compose.yml` or `grafana/` | Copy to the Pi, then `sudo docker compose up -d` (add `--force-recreate grafana` for provisioning changes). |

Useful checks on the Pi:

```bash
systemctl status microbit-bridge        # bridge running?
sudo docker compose ps                  # containers up? (run in this folder)
curl -s "localhost:8086/query?db=microbit" --data-urlencode "q=SELECT last(*) FROM bme280"
```

## Data format

`id,temperature_C,humidity_pct,pressure_hPa`, one line per reading. The bridge
discards anything malformed or out of range. Lines starting with `#` are status
messages from the micro:bit (for example `# no BME280 on I2C`); they are logged but
not stored. Each reading goes to the `bme280` measurement with the id as the
`sensor` tag. Timestamps come from the Pi's clock, which is NTP-synced.

## Troubleshooting

| Message | Meaning / what to try |
|---|---|
| `micro:bit not found, waiting for it to be plugged in...` | Check the cable carries data (some are charge-only); `ls /dev/ttyACM*`. |
| `micro:bit says: # no BME280 ...` | No sensor answered on I²C. Recheck the wiring; the LEDs scroll the same message. |
| `serial error: ... Permission denied` | User not in `dialout`: `sudo usermod -aG dialout $USER`, then restart the service. |
| `InfluxDB not ready` | `sudo docker compose ps` in this folder; check the container is up. |
| Nothing in Grafana | `journalctl -u microbit-bridge -n 50` for `stored:` lines; widen the time range. |

## Notes

- The micro:bit isn't strictly needed: the BME280 can be wired straight to the Pi's
  I²C pins (3.3 V → pin 1, GND → pin 6, SDA → pin 3, SCL → pin 5) and read there.
  The micro:bit was used here for experimenting and for its LED matrix display.
- InfluxDB is bound to `127.0.0.1` and has no authentication, so it is reachable
  only from the Pi itself.
- An earlier Bluetooth/CircuitPython design was dropped. The micro:bit's USB goes
  through its interface chip, so CircuitPython has no `CIRCUITPY` drive, and
  MicroPython on the micro:bit can't do Bluetooth LE.

## Next steps

- [`../solo_micro`](../solo_micro): the stand-alone version with the LED display only.
