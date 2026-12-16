---
id: T100
title: Can a phone on the table feel a pen double tap? (phone motion-sensor sweep)
date: 2026-12-12
config: C19
status: partial
headline: For picking the phone closest to a tap, motion-sensor strength scaled to each phone's own quiet level was right at 9 of 10 spots, and so was microphone click timing (offset learned from the taps); motion-sensor timing cannot work (16.7 ms samples vs < 1 ms differences) and click loudness did not separate the phones. Raw strength alone depends on the phone (one 4-8x the other, one only via its gyroscope). Decision - select by motion-sensor strength: no calibration, unaffected by room noise. Quiet room, 12 taps, 2 phones.
---

## Aim
Feasibility for calibration-free phone pairing: can a phone lying on the table feel a pen double tap next to it through Chrome's `devicemotion` sensors, clearly more than a phone further away? First test of the phone-link motion streaming (server.py step 7).

## Setup
C19 puck at the centre of the MDF plank, plain TDOA with T099's settings (`puck_bridge.py --no-led`: 30 mV fast-rise trigger, tap 2 180-400 ms after tap 1, 50 mV sharpness gate). `server.py --tunnel`; both phones joined by QR code, no calibration. Each phone streamed accelerometer and gyroscope samples (Chrome on Android 10, 59.9 Hz, values in 0.1 m/s² and 0.1 °/s steps) with phone time and laptop time (clock offset from the 2 s pings).

Phones at the far line, just outside the tap spot, flat, screen up, cases on:
| Phone | Angle | Note |
|---|---|---|
| U1 | 0° | case on |
| U2 | 120° | case on, an object inside the case - sits less firmly on the table |

Both phones were also streaming their microphones (16 kHz, phone audio processing off), recorded by the server per phone; these recordings were analysed after the run (section "Microphones" below).

Code: phone_link `server.py` (step 7), `puck_bridge.py`, `analysis/phone_imu_sweep.py`. Data: `data\` here (copies of `phone_link\logs\events_20261212_215602.jsonl`, `logs\puck_20261212_215610\taps.csv` + `events.csv`, `recordings\session_20261212_215602\*_imu.csv` and the two phone recordings as `*_audio.wav`).

## Procedure
One firm pen double tap at each 30° spot from 0° to 330°, anticlockwise, at the far line - 12 double taps (all detected as doubles; earlier events in the puck log were rejected by the gate or were single taps and redone). Taps are matched to spots by sweep order.

Analysis: tap 1's time = capture arrival - 551 ms (median of the clearest accelerometer peaks); tap 2 = tap 1 + the gap the puck measured. For each tap and phone: the largest response in ±35 ms (about 4 samples) around each tap time - accelerometer = |vertical acceleration - running median|, gyroscope = |rotation rate|. Reference: each phone's 99th percentile of the same statistic over quiet stretches with the phone lying still (about 1700 windows each). "Felt both taps" = both tap windows above that level.

## Physical observations
User: U1's phone at 0°, U2's at 120°; one double tap per spot; cases on; U2's case has an object in it, so it does not couple so well to the table; nothing odd during the sweep.

## Results
Timing: in every clear response the spike lands on the predicted tap times. Tap 1 comes 551 ms before the capture reaches the laptop (two clearest taps agree within 6.5 ms), i.e. the puck's 450 ms window plus transfer and processing.

Quiet level (99th percentile, 70 ms windows): U1 0.1 m/s² and 0.14 °/s; U2 0.2 m/s² and 0.22 °/s. U1's accelerometer reached 0.2 in 0.4 % of quiet windows; U2's gyroscope reached 0.5 °/s in 0.2 %.

Peak response at tap 1 / tap 2 (acceleration m/s², rotation °/s):
| Spot | Puck | Puck sharpness (mV) | U1 acc | U1 gyro | U2 acc | U2 gyro | Felt both taps |
|---|---|---|---|---|---|---|---|
| 0 | 342 | 891 | **0.80** / 0.10 | 0.50 / 0.36 | 0.10 / 0.00 | 0.20 / 0.14 | U1 (gyro) |
| 30 | 32 | 350 | 0.00 / 0.10 | 0.10 / 0.22 | 0.00 / 0.00 | 0.10 / 0.10 | - |
| 60 | 58 | 534 | 0.00 / 0.00 | 0.22 / 0.10 | 0.10 / 0.10 | 0.22 / 0.14 | - |
| 90 | 89 | 536 | 0.10 / 0.00 | 0.10 / 0.14 | 0.10 / 0.30 | 0.61 / 0.51 | U2 (gyro) |
| 120 | 113 | 800 | 0.00 / 0.00 | 0.10 / 0.00 | 0.00 / 0.10 | **0.73 / 0.98** | U2 (gyro) |
| 150 | 116 | 779 | 0.20 / 0.00 | 0.14 / 0.20 | 0.10 / 0.20 | 0.72 / 0.51 | U2 (gyro) |
| 180 | 177 | 1270 | 0.00 / 0.10 | 0.10 / 0.10 | 0.10 / 0.10 | 0.71 / 0.42 | U2 (gyro) |
| 210 | 194 | 565 | 0.10 / 0.10 | 0.20 / 0.10 | 0.00 / 0.10 | 0.14 / 0.14 | - |
| 240 | 260 | 889 | 0.30 / 0.20 | 0.20 / 0.22 | 0.00 / 0.10 | 0.14 / 0.14 | U1 (acc + gyro) |
| 270 | 286 | 839 | **0.50 / 0.60** | 0.22 / 0.28 | 0.00 / 0.00 | 0.22 / 0.24 | U1 (acc + gyro) |
| 300 | 296 | 689 | 0.20 / 0.10 | 0.14 / 0.22 | 0.00 / 0.10 | 0.20 / 0.14 | - |
| 330 | 309 | 1081 | 0.20 / **0.60** | 0.14 / 0.57 | 0.00 / 0.00 | 0.10 / 0.10 | U1 (acc) |

![Peak response of each phone at the two tap times, per tap spot](response_vs_angle.png)

![Raw signals around the double tap next to each phone: U1's accelerometer at 0°, U2's gyroscope at 120°](timing_example.png)

### Microphones (analysed after the run)
Both clicks of all 12 double taps were found in both phones' recordings (high-pass 2 kHz; the click pair located as the two peaks the puck's measured gap apart, within ±150 ms of the predicted tap time). Click peaks were -11.1 to -2.9 dBFS against a background of about -82 dBFS (-76 dBFS at 240-270°).

| Spot | 0 | 30 | 60 | 90 | 120 | 150 | 180 | 210 | 240 | 270 | 300 | 330 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Arrival, U2 - U1 (ms) | **15.6** | 13.8 | 12.6 | 11.7 | **11.1** | 11.6 | 12.0 | 12.4 | 12.7 | 13.1 | 13.8 | 14.1 |
| Loudness, U1 - U2 (dB) | 0.8 | 1.2 | -2.6 | 4.7 | 2.8 | -1.7 | 3.0 | -2.8 | -1.2 | 0.0 | -0.5 | 0.8 |

The arrival difference is largest at U1's phone (0°) and smallest at U2's (120°). Against the air-path difference expected for phones at 0° and 120° (radius taken as ~45 cm, taps ~5 cm in front of them, 343 m/s), it correlates at r = 0.956; after removing one fixed offset of 12.8 ms the largest residual is 0.86 ms (RMS 0.39 ms). Loudness shows no such pattern.

![Tap-click arrival difference between the two phones' microphones (pink, minus a fixed 12.8 ms offset) against the air-path geometry (grey)](mic_arrival.png)

### Which phone is closest? (re-scored for selection, after the run)
The selection question is not "is a phone right next to the tap" but "which phone is closest". Each method was scored against the truly closest phone; 60° and 240° are equally far from both phones and are not scored (`nearest_phone.csv`).
- **Motion strength:** per phone, the best of its accelerometer and gyroscope peaks over the two tap windows, divided by that phone's own 99th-percentile quiet level; the higher score wins.
- **Microphone timing:** arrival difference minus an offset learned from the taps themselves (midpoint of the largest and smallest difference, 13.4 ms; the geometric fit gave 12.8 ms).
- **Motion timing (earliest phone):** not scorable - the vibration reaches the near phone < 1 ms before the far one, the phones sample every 16.7 ms and their clocks are matched only to tens of ms; both phones' spikes fell in the same sample.
- **Microphone loudness:** no pattern (table above).

| Spot | 0 | 30 | 60 | 90 | 120 | 150 | 180 | 210 | 240 | 270 | 300 | 330 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Closest phone | F | F | tie | S | S | S | S | S | tie | F | F | F |
| Motion score F / S | **8.0** / 0.9 | 1.6 / 0.4 | 1.6 / 1.0 | 1.0 / 2.7 | 0.7 / **4.4** | 2.0 / 3.2 | 1.0 / 3.2 | 1.4 / 0.6 ✗ | 3.0 / 0.6 | 6.0 / 1.1 | 2.0 / 0.9 | 6.0 / 0.4 |
| Mic timing (ms, + = F first) | +2.25 | +0.38 | -0.75 | -1.69 | -2.25 | -1.81 | -1.37 | -0.94 | -0.63 | -0.31 ✗ | +0.38 | +0.69 |

| Method | Closest phone picked (10 spots) | Wrong at |
|---|---|---|
| Motion strength (scaled to own quiet level) | **9 / 10** | 210° |
| Microphone timing (offset learned from taps) | **9 / 10** | 270° |
| Motion timing (earliest phone) | not possible | - |
| Microphone loudness | no separation | - |

Under this framing U1's strong response at 270° is correct (his phone is closer to 270° than U2's is), which is why the motion-strength picture is much better than in the "next to a phone" view above.

## Analysis
The phones do feel pen taps, and the timing is exact: the responses sit on tap 1 and tap 2 of the double tap to within a sample, so the clock matching (ping-based offset) is good enough for this. Matching a response to both taps at the times the puck measured is a strong filter - a quiet phone almost never shows two such spikes the right distance apart by chance - so even one- or two-step responses (0.1-0.2 m/s²) become usable when they appear at both tap times.

How strongly a phone feels a tap is not a clean function of distance. U1's phone (0°) responded to the tap next to it (0.80 m/s², tap 1 only) and at 330°, but also strongly at 270° and 240° (90-120° away, both taps), and hardly at all at 30° and 60°. The 30° tap was the weakest of the sweep (350 mV at the puck against 840-1080 mV at 270-330°), which explains part of that side, but not the 270° response. Whether it comes from the phone (orientation, case) or from the table (supports, joins) can't be separated with one placement. U2's phone, with an object in its case, barely moved vertically (never above 0.3 m/s²) but rocked: its gyroscope showed both taps at 90-180° (0.42-0.98 °/s against a 0.22 °/s quiet level) and nothing elsewhere - the gyroscope was the better sensor for this phone, with its peak at the tap right next to it.

So sensor amplitude cannot be compared between phones (U1's accelerometer gives 4-8× U2's for comparable taps), and the strongest phone is not always the nearest. As a pairing rule, "the phone that felt both taps" would have given the right phone or a neighbouring spot (within 30°) at 0°, 90°, 120°, 150° and 330°, a 60°-off spot at 180°, wrong at 240° and 270° (U1's phone, 90-120° away), and no phone at 30°, 60°, 210° and 300°.

The puck's own angle errors in this run (single double taps, phones and their cases on the table) were median 12° with -34° at 150° and +16 to +20° at 240-270° (T099's known bias there).

Limits: one double tap per spot, one placement, tap strength not controlled (350-1270 mV at the puck), two phones of the same model but different case contents.

Microphones: the timing of the click in the air carries the geometry well - which phone heard it first, and by how much, follows the expected air path closely (the ~4.5 ms spread matches sound in air; vibration through the MDF at ≈615 m/s would give about half that). Comparing the two phones works because their recordings are continuous sample-accurate timelines, so the offset between them stays fixed during a session; it does not rely on the 2 s ping clock sync, which is far too coarse for this. Loudness does not separate the phones, probably because the whole plank radiates the click and the click peaks sit close to full scale. The catch is the fixed offset (12.8 ms here): it is larger than the effect (±2 ms), differs for every pair of phones and every session, and has to be learned before "who heard it first" can be read - e.g. by fitting phone positions and offsets together over the first few taps, with the puck's angle for each tap. Clock drift between phones was not visible over the 100 s. Limits: quiet room only, two phones, geometry assumed (radius not measured); people talking or background noise near a phone may mask the clicks - untested.

## Decision & next
**Decision (user, 12 Dec): select the live phone by motion-sensor strength - no calibration.** On each double tap every phone gets a score (best sensor, both tap times, relative to its own quiet level); a clear winner becomes the live mic; when scores are unclear, fall back to each phone's direction learned from earlier confident picks (the puck's angle for those taps), otherwise keep the current phone, so a phone is always streaming. Reasons: 9/10 closest-phone picks here, no set-up step, and vibration is unaffected by room noise (HERD's use case), unlike microphones. Accepted cost: the server waits for the phones' motion samples (sent in 200 ms batches, then the network), estimated 0.2-0.5 s extra before the mic switch and LED - acceptable because the puck is meant to slow conversation down. To measure once built.
Methods tried and set aside: motion-sensor timing (physically too coarse); microphone loudness (no separation); microphone timing (works in quiet, 9/10, but needs a learned offset per pair of phones that resets when a stream restarts, and is untested in noise) - kept as future work and a possible second vote.

Motion sensors (detail): feasible as evidence, not as a location on its own. Pairing and self-correction should (1) use both sensors, each against that phone's own quiet level; (2) require a response at both tap times the puck measured (timing gate); (3) combine it with the puck's angle and with repetition (median of a phone's clear taps) rather than trust one tap's strongest phone. Motion-sensor timing cannot locate taps: the wave crosses 0.5 m of MDF in under 1 ms (≈615 m/s, T099), while the phones sample every 16.7 ms.
Microphones: click arrival time is the most promising cue found so far for locating phones without calibration, but it must survive noise before it is worth building on - the HERD use case is noisy rooms.
Next (T101): repeat with 3 double taps per spot at a steady strength, then swap the two phones' positions (phone vs table effect), and U2's phone with the object taken out of the case; record the microphones throughout, then repeat with background noise (e.g. café noise from a speaker) to see whether the clicks can still be timed.

## Notes (user)
<!-- User's own section. Claude never edits anything here. -->
