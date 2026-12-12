# MicroPython on micro:bit: BME280 -> USB serial -> Raspberry Pi
#
# Prints one line per reading over the USB cable (115200 baud):
#     id,temp_C,humidity_pct,pressure_hPa      e.g.  lounge,21.37,45.2,1013.25
# and shows the values on the LED matrix like solo_micro does.
#
# Needs bme280_microbit.py (from ../solo_micro) on the micro:bit as well.
# Wiring (3.3 V only): 3V->VIN, GND->GND, P19->SCL, P20->SDA
from microbit import *
import bme280_microbit

SENSOR_ID = "lounge"  # letters/digits only; becomes the "sensor" tag in Grafana
SLOT_MS = 3000        # each value occupies the screen for 3 s (3 values -> ~9 s)
INTERVAL_MS = 10000   # one reading every 10 s

display.show(Image.HEART)  # proves the script started
sleep(500)

found = i2c.scan()
addr = 0x76 if 0x76 in found else (0x77 if 0x77 in found else None)

sensor = None
if addr is None:
    print("# no BME280 on I2C, found:", [hex(a) for a in found])
    display.scroll("No BME280 I2C:" + str([hex(a) for a in found]))
else:
    try:
        sensor = bme280_microbit.BME280(i2c=i2c, address=addr)
    except Exception as e:
        print("# init error:", e)
        display.scroll("Init err " + str(e))


def show_for_3s(text):
    per_char = SLOT_MS // len(text)
    display.show(text, delay=per_char, clear=False, wait=True)


while True:
    start = running_time()
    if sensor is None:
        show_for_3s("T%d" % temperature())  # CPU temperature fallback, nothing sent
        continue
    try:
        temp, press_pa, hum = sensor.values()  # degC, Pa, %RH
        press = press_pa / 100
        # Lines starting with '#' are ignored by the bridge; this one is data.
        print("%s,%.2f,%.1f,%.2f" % (SENSOR_ID, temp, hum, press))
        show_for_3s("T%d" % round(temp))
        show_for_3s("H%d" % round(hum))
        show_for_3s("P%d" % round(press))
    except Exception as e:
        print("# read error:", e)
        display.scroll("Err " + str(e))
    left = INTERVAL_MS - (running_time() - start)
    if left > 0:
        sleep(left)
