---
id: T008
title: Double-tap detection, first run (cap-1.1)
date: 2026-11-17
config: C6
status: partial
headline: Capture works on the Pico; 6/10 doubles detected but 2 were false (39, 62 ms) - natural spacing is 205-275 ms (straddles the 250 ms limit) and the desk wobbles at ~46-48 Hz for >400 ms after each tap
---

## Aim
First test of the double-tap mode: does the Pico capture both taps, and how long does the desk ring (to set the dead time)?

## Setup
Config C6 (W + B). Firmware cap-1.1 double-tap mode: full-speed (500 kS/s) snapshots 10 ms pre / 15 ms post around each tap, 1 ms envelope (max |x - baseline| per disc) for 400 ms; trigger 30 mV; re-arm for tap 2 once every disc < 15 mV for 5 ms; tap 2 within 250 ms. `tap.py --double --discs AB`. Data: `C:\IoT\research\T008_double_tap\` (events.csv, evt_*.npz).

## Procedure
5 double taps beyond W, 5 beyond B, at the user's natural pace.

## Physical observations
None recorded.

## Results
- 10 events captured, no Pico errors.
- Real second taps (from the envelope): caught at 224, 229, 236, 245 ms; missed at 253, 257, 260, 276 ms (beyond 250 ms).
- False doubles at 39 and 62 ms: peaks of a slow wobble, period 21-22 ms (~46-48 Hz), 25-35 mV, lasting the whole 400 ms.
- Re-arm erratic: 16-166 ms, twice never (the wobble sits at 10-17 mV, around the 15 mV re-arm level).
- Direction from tap 1: W first in 4/5 beyondW, B first in 5/5 beyondB.

## Analysis
The capture design works on hardware. Two rule problems: the window was too short for this user's spacing, and the raw-amplitude trigger cannot separate tap 2 from the desk's slow wobble. The steady 21-22 ms period suggests a desk mode rather than 50 Hz mains (which would be exactly 20 ms), but 1 ms envelope resolution cannot rule mains out.

## Decision & next
cap-1.2: window 100-400 ms after tap 1 (minimum gap removes the early false doubles), and the "ringing died" rule made report-only (T009).

## Notes (user)
<!-- User's own section. Claude never edits anything here. -->
