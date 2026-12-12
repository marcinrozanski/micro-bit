# micro:bit → USB → Raspberry Pi → Grafana

A BME280 sensor on a micro:bit sends temperature, humidity and pressure
over the USB cable to a Raspberry Pi, which stores them in InfluxDB for Grafana.

```
BME280 ──I2C──> micro:bit ──USB serial──> Raspberry Pi ──> InfluxDB ──> Grafana
              (MicroPython)              (bridge.py)
```

The micro:bit side reuses the working driver from [`../solo_micro`](../solo_micro),
so the readings are identical to the stand-alone station. The micro:bit also
still shows the values on its LED matrix.

## Files

| File | Where it goes | Purpose |
|---|---|---|
| `main.py` | micro:bit | Reads the BME280 every 10 s, prints one CSV line over USB, shows values on the LEDs |
| `bme280_microbit.py` | micro:bit | BME280 driver (copy of the fixed one in `solo_micro`) |
| `bridge.py` | Pi | Reads the micro:bit's serial port and writes to InfluxDB |
| `docker-compose.yml` | Pi | InfluxDB 1.8 + Grafana |
| `grafana/` | Pi | Auto-provisioned InfluxDB data source and dashboard |
| `pi_setup.sh` | Pi | One-time root setup: Docker, containers, venv, boot service |

## 1. Wire the sensor (3.3 V only)

| BME280 | micro:bit |
|--------|-----------|
| VIN    | 3V        |
| GND    | GND       |
| SCL    | P19       |
| SDA    | P20       |

Keep the sensor a few centimetres from the board, because the micro:bit runs warm.

## 2. Set up the micro:bit (from a PC)

The micro:bit needs MicroPython. If it isn't installed yet, flash it from
<https://python.microbit.org> (see `solo_micro/README.md`). Then:

```powershell
pip install microfs
ufs put bme280_microbit.py
ufs put main.py
```

Edit `SENSOR_ID` in `main.py` first if you want a different name (letters and
digits only). To check it works, open the serial port at 115200 baud: a line like
this should appear every 10 seconds:

```
lounge,20.41,53.6,1013.15
```

Close the serial monitor before using `ufs` again, because only one program can
hold the port.

## 3. Set up the Pi

Copy this folder to `~/microbit-grafana/pi` on the Pi, then run:

```
cd ~/microbit-grafana/pi
sudo bash pi_setup.sh
```

The script does the following:
- installs Docker (`docker.io`, `docker-compose`);
- adds you to the `docker` and `dialout` groups;
- creates the `~/mb` venv with `pyserial` and `requests`;
- starts InfluxDB and Grafana;
- installs and starts the `microbit-bridge` systemd service, which also starts on boot.

Plug the micro:bit into any USB port on the Pi. The bridge finds it automatically
by its USB ID and starts storing readings:

```
journalctl -u microbit-bridge -f
# connected to /dev/ttyACM0
# stored: lounge,20.41,53.6,1013.15
```

Unplugging is fine: the bridge keeps retrying and reconnects when the micro:bit
comes back. To pin a port, add it to `ExecStart`, for example `bridge.py /dev/ttyACM0`.

If you already run Grafana on the Pi, delete the `grafana` service from
`docker-compose.yml` before running the setup, because both would use port 3000.

## 4. Grafana

Open `http://<pi-address>:3000`. The default login is `admin` / `admin`, and
Grafana asks you to change it. The **InfluxDB-microbit** data source and the
**micro:bit weather station** dashboard are already set up. The dashboard shows
current values and graphs for temperature (°C), humidity (%RH) and pressure (hPa).

For your own panels, use InfluxQL against database `microbit`:

```
SELECT mean("temperature") FROM "bme280" WHERE $timeFilter GROUP BY time($__interval), "sensor" fill(null)
```

## Updating a running setup

| Changed | Do |
|---|---|
| `main.py` | Plug the micro:bit into a PC, `ufs put main.py`, press reset |
| `bridge.py` | Copy it to the Pi, then `sudo systemctl restart microbit-bridge` |
| `docker-compose.yml` or `grafana/` | Copy to the Pi, then `sudo docker compose up -d` (add `--force-recreate grafana` for provisioning changes) |

Useful checks on the Pi:

```
systemctl status microbit-bridge        # bridge running?
sudo docker compose ps                  # containers up? (run in this folder)
curl -s "localhost:8086/query?db=microbit" --data-urlencode "q=SELECT last(*) FROM bme280"
```

## Data format

`id,temperature_C,humidity_pct,pressure_hPa`, one line per reading. The bridge
validates each line and discards anything malformed or out of range. Lines
starting with `#` are status messages from the micro:bit (for example `# no BME280
on I2C`) and are logged but not stored. Each reading goes to the `bme280`
measurement with the id as the `sensor` tag. Timestamps come from the Pi's clock,
which is NTP-synced.

## Troubleshooting

| Symptom | Try |
|---------|-----|
| `micro:bit not found, waiting for it to be plugged in...` | Check the cable carries data (some are charge-only); `ls /dev/ttyACM*` |
| `micro:bit says: # no BME280 ...` | Recheck the wiring; the LEDs scroll the same message |
| `serial error: ... Permission denied` | User not in `dialout`: `sudo usermod -aG dialout $USER`, then restart the service |
| `InfluxDB not ready` | `sudo docker compose ps` in this folder; check the container is up |
| Nothing in Grafana | `journalctl -u microbit-bridge -n 50` for `stored:` lines; widen the time range |

## Notes

- InfluxDB is bound to `127.0.0.1` and has no authentication, so it is reachable
  only from the Pi itself.
- The earlier Bluetooth/CircuitPython design was dropped. The micro:bit's USB goes
  through its interface chip, so CircuitPython has no `CIRCUITPY` drive, and
  MicroPython on the micro:bit can't do Bluetooth LE.
