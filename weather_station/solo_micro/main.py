from microbit import *
import bme280_microbit  # upload this driver to the micro:bit too

SLOT_MS = 3000  # each reading occupies the screen for 3 s

display.show(Image.HEART)  # proves the script started
sleep(500)

# Find the BME280 on I2C (it lives at 0x76 or 0x77 depending on the board)
found = i2c.scan()
addr = 0x76 if 0x76 in found else (0x77 if 0x77 in found else None)

sensor = None
if addr is None:
    display.scroll("No BME280 I2C:" + str([hex(a) for a in found]))
else:
    try:
        sensor = bme280_microbit.BME280(i2c=i2c, address=addr)
    except Exception as e:
        display.scroll("Init err " + str(e))


def show_for_3s(text):
    # Show each character still (no scrolling), splitting 3 s across them
    per_char = SLOT_MS // len(text)
    display.show(text, delay=per_char, clear=False, wait=True)


while True:
    if sensor is None:
        show_for_3s("T%d" % temperature())  # built-in CPU temperature fallback
        continue
    try:
        temp, press_pa, hum = sensor.values()  # degC, Pa, %RH
        show_for_3s("T%d" % round(temp))            # e.g. T 2 1
        show_for_3s("H%d" % round(hum))             # e.g. H 4 5
        show_for_3s("P%d" % round(press_pa / 100))  # e.g. P 1 0 1 3
    except Exception as e:
        display.scroll("Err " + str(e))
