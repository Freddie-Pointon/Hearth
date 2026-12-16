# led_test.py - first light for the 24-LED WS2812B ring (The Pi Hut Ring24, RGB)
#
# Wiring (6 Dec 2026, spare breadboard):
#   Pico pin 40 (VBUS) -> + rail -> 1N4001 (band towards ring) -> ring VCC (~4.3 V)
#   Pico pin 18 (GND)  -> - rail -> ring GND      (piezo board keeps pin 38 / AGND 33)
#   Pico pin 20 (GP15) -> 510 ohm (at ring end) -> ring DIN
#   100 uF 50 V across ring VCC / GND, stripe to GND
#
# Run with the capture firmware stopped:
#   Thonny: open this file, Run (F5)      or      mpremote run led_test.py
#
# Brightness is capped: full white on 24 LEDs would draw ~1.4 A (USB gives
# ~0.5 A, 1N4001 is rated 1 A). MAX keeps the worst case here around 0.15 A.

import time
import machine
import neopixel

PIN = 15        # GP15 = physical pin 20
N = 24          # LEDs on the ring
MAX = 25        # per-channel cap, out of 255

np = neopixel.NeoPixel(machine.Pin(PIN), N)


def clip(c):
    return tuple(min(v, MAX) for v in c)


def show(colours):
    for i, c in enumerate(colours):
        np[i] = clip(c)
    np.write()


def off():
    np.fill((0, 0, 0))
    np.write()


def step(msg, secs):
    print(msg)
    time.sleep(secs)


try:
    off()
    step("0. all off (clears any random LEDs from power-up)", 1)

    # 1. One LED only: proves the data line works at the lowest current.
    np[0] = clip((25, 0, 0)); np.write()
    step("1. LED 0 red - this is where the ring's DIN enters", 2)

    # 2. Each colour on all 24: checks R/G/B order and that every LED responds.
    for name, c in (("red", (25, 0, 0)), ("green", (0, 25, 0)), ("blue", (0, 0, 25))):
        np.fill(clip(c)); np.write()
        step("2. all " + name, 1.5)

    # 3. Chase: confirms index order and which way round the ring counts.
    print("3. warm dot going round x2 (note which way it moves)")
    for _ in range(2):
        for i in range(N):
            off()
            np[i] = clip((25, 10, 0))
            np.write()
            time.sleep(0.08)

    # 4. Warm arc of 5 LEDs: roughly what the puck will show towards a tap.
    arc = [(0, 0, 0)] * N
    for k, level in zip(range(-2, 3), (6, 15, 25, 15, 6)):
        arc[k % N] = (level, level * 2 // 5, 0)
    show(arc)
    step("4. warm arc centred on LED 0", 3)

    off()
    print("done - ring off")

except KeyboardInterrupt:
    off()
    print("stopped - ring off")
