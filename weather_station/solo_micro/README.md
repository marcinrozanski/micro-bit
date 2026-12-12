# micro:bit Weather Station

A BBC micro:bit reads temperature, humidity and air pressure from a BME280 sensor
and shows them on its 5×5 LED matrix.

## Components

| Part | Notes |
|---|---|
| **BBC micro:bit V2** (nRF52833) | Running MicroPython. V1 should work too, but it has less storage. |
| **KEYESTUDIO BBC Micro:bit Expansion Board / Breakout Adapter Shield** | Compatible with micro:bit V1 and V2. Breaks out the edge-connector pins, including P19 (SCL) and P20 (SDA), to header pins. |
| **GY-BME280-3.3 sensor module** (pre-soldered BME280, 3.3 V) | High-precision temperature, humidity and pressure sensor using I²C. |
| 4 × female-to-female jumper wires | Connect the sensor to the shield. |
| Micro-USB cable | Gives the micro:bit power and a connection to the PC. |

## Wiring

The BME280 uses **I²C**. On the micro:bit, I²C runs on pins **P19 (SCL)** and **P20 (SDA)**.
Plug the micro:bit into the Keyestudio shield, then connect:

| GY-BME280 pin | Shield / micro:bit pin |
|---|---|
| VIN (VCC) | **3V** (3.3 V). On the shield headers this is usually labelled **V**. |
| GND | **G** (GND) |
| SCL | **P19**, signal pin **S** in the 19 row on the shield |
| SDA | **P20**, signal pin **S** in the 20 row on the shield |

- Power the module from **3.3 V**, because this is the 3.3 V version of the board.
  If your shield has a power-select jumper or switch, set it to 3.3 V.
- Leave the CSB and SDO pins unconnected, if your module has them. With this wiring the
  sensor answers on I²C address **0x76**. The script also checks 0x77 automatically.

## How it works

```
BME280 ──I²C (P19/P20)──► micro:bit ──► 5×5 LED matrix
```

1. At startup the micro:bit shows a ♥, which means the script is running.
2. It scans the I²C bus to find the BME280 at 0x76 or 0x77.
3. It then repeats the cycle below forever, using a fresh reading each time:

| 0–3 s | 3–6 s | 6–9 s |
|---|---|---|
| `T` `2` `1` → 21 °C | `H` `4` `5` → 45 % humidity | `P` `1` `0` `1` `3` → 1013 hPa |

The 5×5 matrix fits only one character at a time. Each value therefore gets a 3-second
window, in which its label letter and digits are shown one after another without scrolling.
To change the window length, edit `SLOT_MS` in `main.py`.

### Messages on the display

| Display | Meaning |
|---|---|
| `No BME280 I2C:[...]` | No sensor answered on the I²C bus. Check the wiring and power. The list shows the addresses that did answer. `[]` means none did. The station then shows only the micro:bit's own CPU temperature, which reads a few degrees high. |
| `Init err ...` / `Err ...` | The sensor was found, but reading it failed. |

## Files

| File | Where it goes | Purpose |
|---|---|---|
| `main.py` | micro:bit | The main program. The micro:bit runs `main.py` automatically when it powers on. |
| `bme280_microbit.py` | micro:bit | The BME280 driver. |
| `requirements.txt` | your PC | Python tools for copying files to the micro:bit. |

`bme280_microbit.py` is based on
[neliogodoi/MicroPython-BME280](https://github.com/neliogodoi/MicroPython-BME280), with
three bugs fixed:
- Signed calibration values were converted wrongly (`_short()` was inverted).
- A parenthesis in the temperature formula was misplaced.
- `sleep()` was called with values in seconds, but on the micro:bit it takes milliseconds.

Without these fixes the readings are nonsense, for example −30 °C and 0 % humidity.

## Setup and flashing

### 1. Flash MicroPython onto the micro:bit (one-time)

1. Connect the micro:bit over USB. It appears as a drive called **MICROBIT**.
2. Open <https://python.microbit.org>, then use **Send to micro:bit**, or download the `.hex` file and
   drag it onto the MICROBIT drive.
   This installs the MicroPython firmware.

> Flashing new firmware erases every file stored on the micro:bit.

### 2. Install the PC tools

The `microbit` module is built into the micro:bit firmware. It is **not** a pip package,
so `pip install microbit` fails. You only need `microfs` on your PC:

```powershell
pip install -r requirements.txt
```

### 3. Copy the program to the micro:bit

```powershell
ufs put bme280_microbit.py
ufs put main.py
ufs ls          # should list: main.py  bme280_microbit.py
```

Then press the **reset** button on the back of the micro:bit.

> **`OSError: 28` when copying** means the micro:bit's storage is full. List the files with
> `ufs ls`, remove any you don't need with `ufs rm <file>`, and try again.

### Alternative: the online editor

At <https://python.microbit.org>, paste `main.py` into the editor.
Add `bme280_microbit.py` through **Project → Open / file manager**, then **Send to micro:bit**.

## Optional: editor autocomplete in VS Code

VS Code can't resolve `from microbit import *` on its own. To get autocomplete, add the official stubs:

```powershell
git clone https://github.com/microbit-foundation/micropython-microbit-stubs
```

Then create `.vscode/settings.json` in the project folder you open in VS Code.
Don't put these settings in your global user settings. The stubs replace Python's
standard library definitions, so they would break autocomplete in other Python projects.

```json
{
  "python.languageServer": "Pylance",
  "python.analysis.typeshedPaths": [
    "C:/path/to/micropython-microbit-stubs/lang/en/typeshed"
  ],
  "python.analysis.extraPaths": ["${workspaceFolder}/weather_station/solo_micro"]
}
```

- `typeshedPaths` must be an **absolute** path to the `lang/en/typeshed` folder, the one that
  contains `stdlib`. Use forward slashes.
- `extraPaths` points at the folder containing `bme280_microbit.py`, so that import resolves too.
  `${workspaceFolder}` is the folder you opened in VS Code. If you open `solo_micro` directly,
  use just `"${workspaceFolder}"`.
- VS Code reads `.vscode/settings.json` **only from the top-level folder you opened**.
  A `.vscode` folder inside a subfolder is ignored.
- After saving, run **Ctrl+Shift+P → Python: Restart Language Server**, or reload the window.

## Next steps

- [`../micro_to_pi`](../micro_to_pi): send the same readings to a Raspberry Pi over
  USB and graph them in Grafana.
- [`../../hello`](../../hello): the simplest possible program, for checking a new board.
