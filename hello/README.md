# micro:bit Hello

The smallest possible micro:bit program: it scrolls `micro:bit` across the 5×5 LED
matrix, waits half a second, and repeats forever. Use it to check that MicroPython
is installed and that you can copy files to the board.

## Components

| Part | Notes |
|---|---|
| **BBC micro:bit V2** (or V1) | Running MicroPython. |
| Micro-USB cable | Gives the micro:bit power and a connection to the PC. |

## Wiring

None. Only the built-in LED matrix is used.

## How it works

```
main.py ──► micro:bit ──► 5×5 LED matrix
```

1. The micro:bit runs `main.py` when it powers on.
2. It scrolls the text `micro:bit` across the display.
3. It pauses for 500 ms and starts again.

## Files

| File | Where it goes | Purpose |
|---|---|---|
| `main.py` | micro:bit | The program. The micro:bit runs `main.py` automatically when it powers on. |

## Setup and flashing

### 1. Flash MicroPython onto the micro:bit (one-time)

Connect the micro:bit over USB; it appears as a drive called **MICROBIT**. Open
<https://python.microbit.org> and use **Send to micro:bit**. This installs the
MicroPython firmware.

> Flashing new firmware erases every file stored on the micro:bit.

### 2. Install the PC tools

```powershell
pip install microfs
```

### 3. Copy the program to the micro:bit

```powershell
ufs put main.py
ufs ls          # should list: main.py
```

Then press the **reset** button on the back of the micro:bit. The text starts scrolling.

> `ufs put main.py` replaces whatever `main.py` is already on the board, for example
> the weather station program. Copy that one back when you are done.

### Alternative: the online editor

At <https://python.microbit.org>, paste `main.py` into the editor and click **Send to micro:bit**.

## Try changing it

| Change | Code |
|---|---|
| Different text | `display.scroll("Hello!")` |
| A picture instead | `display.show(Image.HAPPY)` |
| Faster scrolling | `display.scroll("micro:bit", delay=80)` (default is 150 ms per step) |

## Next steps

- [`../weather_station/solo_micro`](../weather_station/solo_micro): read a BME280
  sensor and show the values on the LEDs.
- [`../weather_station/micro_to_pi`](../weather_station/micro_to_pi): send the
  readings to a Raspberry Pi and graph them in Grafana.
