---
id: T067
title: LED ring noise check - arc, full ring and glide vs off (hands off)
date: 2026-12-06
config: C12
status: pass
headline: A held arc (and even all 24 LEDs) adds no measurable noise on A, B or C (median change -1 / 0 / -1 mV, trigger signal peak <= 6.6 mV vs 40 mV trigger); gliding adds 1-2-sample spikes up to ~23 mV on A at every frame write, which the 3-in-a-row trigger ignores
---

## Aim
Check whether the new 24-LED ring adds noise to discs A, B and C before it is used in the product loop. The product holds a lit arc while armed and during every capture, and glides the arc to a new direction after a double tap, so both states are tested. Pass criteria (agreed 6 Dec): for the arc, on every disc, the median 250 ms max deviation rises by less than 2 mV over off, and nothing reaches 20 mV (half the 40 mV double-tap trigger). Full ring and glide are for information.

## Setup
Config C12 = C11 + LED ring: WS2812B Ring24 (RGB) on GP15 (pin 20) through 510 Ohm at the ring end; power from VBUS (pin 40) through a 1N4001 (~4.3 V at the ring) with 100 uF across the ring supply; ring ground on its own wire to pin 18 (the piezo board keeps pin 38 and AGND pin 33); LED parts on a separate breadboard. Ring position relative to the discs not recorded (direction calibration not yet done).
Firmware cap-1.5 (cap-1.4 capture code unchanged; adds LED commands and a raw untriggered SNAP; cap-1.4 backed up in `code\_backup_cap-1.4\`). Code files-3c10ba6dee. Command: `py led_noise.py` (defaults: 10 s DIAG, 5 snapshots, brightness 60/255). Data: `C:\IoT\research\T067_led_noise\`.
T066 was a false start of the same test (the laptop script crashed reading the DIAG header after step 1; fixed and re-run as T067).

## Procedure
Hands off, no taps. Six steps in order: off -> arc -> full -> glide -> arc -> off (the repeats show drift). Each step: LED command, 1 s settle, 10 s DIAG (max |deviation| from the start-of-run baseline per 250 ms window), then five raw 60 ms snapshots (166.7 kS/s per disc).
- off: ring powered, all LEDs dark
- arc: 5-LED warm arc (255, 100, 0 x 60/255) at 0 deg - the product's resting state
- full: all 24 LEDs at the same colour and brightness
- glide: arc gliding 0 -> 180 -> 0 deg continuously, 400 ms per leg, eased, 50 frames/s (500 frames in the DIAG)

## Physical observations
None recorded.

## Results
| State (steps) | DIAG window median A / B / C (mV) | window max | raw rms | trigger signal peak, 3 in a row |
|---|---|---|---|---|
| off (1, 6) | 11 / 12 / 10 | 15 / 17 / 13 | 2.4 / 2.2 / 1.8 | 5.3 / 5.9 / 4.4 |
| arc (2, 5) | 10 / 12 / 9 | 12 / 15 / 11 | 2.4 / 2.3 / 1.8 | 6.6 / 5.9 / 4.4 |
| full (3) | 10 / 12 / 9 | 11 / 16 / 11 | 2.5 / 2.3 / 1.9 | 4.6 / 4.9 / 3.0 |
| glide (4) | 19 / 14 / 12 | 23 / 18 / 15 | 2.6 / 2.7 / 2.1 | 6.8 / 6.1 / 3.9 |

- Arc vs off: median change -1 / 0 / -1 mV (limit < 2), worst 12 / 15 / 11 mV (limit < 20) -> **PASS**. Full ring: same as arc.
- Glide vs off: median +8 / +2 / +2 mV, worst 23 / 18 / 15 mV -> over both limits (info only).
- Glide snapshots: deviations above 13 mV only at 14.4, 34.8 and 54.6 ms into each snapshot (every 20 ms = every frame write), each 1-2 samples long (6-12 us); largest per snapshot A 17-23 mV, B 13-15 mV, C 10-15 mV. Off snapshots never exceed 11.3 / 12.1 / 9.7 mV.
- Resting levels stable: DIAG base counts 2062-2063 / 2066-2070 / 2066-2068 over all six steps; no FIFO overflows.
- Spectrum: no LED switching line in arc or full on any disc. The ~35-40 kHz hump is present in every state, including off. Glide raises only the lowest bins (< 100 Hz): A's mean moved by up to ~1.5 mV as the arc travelled.

![DIAG max-deviation windows per step (bar = median)](led_noise_windows.png)

![Noise spectrum per LED state (mean of the 60 ms snapshots)](led_noise_spectrum.png)

## Analysis
A steady arc is invisible to the front end: the WS2812s' own PWM current puts no measurable line in the spectrum, and noise, window maxima and the trigger signal are the same as with the ring dark, even with all 24 LEDs lit. This is the state the LEDs are in during every capture, so the ring can stay lit while armed.

The glide noise comes from the frame writes, not from lit LEDs: the spikes line up with the 20 ms frame period and last no longer than one write (~0.7 ms for 24 LEDs at 800 kHz). Whether they come from the 800 kHz data edges on GP15 or the LED current stepping at each update is not separated here; A is hit hardest. The spikes are 1-2 samples long, so the firmware's 3-in-a-row fast-rise rule never sees them (glide peak 6.8 mV vs 5.3 mV off, against a 40 mV trigger), but they would sit inside captured waveforms and could disturb onset timing on weak taps.

Limits: one 10 s DIAG and five snapshots per state, hands off, one table; DIAG runs the CPU at 125 MHz, not the 200 MHz used while armed for a double tap; ring placement not recorded; "off" is the ring powered but dark (the last diag without the ring, 6 Dec after the chip swap, gave 11-12 / 10-11 / 10 mV, the same as off here).

## Decision & next
- Keep the arc lit while armed and during captures.
- Glide only between events (after the capture is sent, before re-arming), as planned. Running the glide while armed would need these frame-write spikes dealt with first.
- Next: calibrate the ring direction (which LED points at 0 deg = disc A, and which way the numbering runs), then the product-loop tap test with off/live blocks.

## Notes (user)
<!-- User's own section. Claude never edits anything here. -->
