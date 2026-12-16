---
id: T099
title: Far pen double taps with place settings on the table (plates, glasses, cutlery, a phone) - first run with onset v3 live
date: 2026-12-12
config: C19
status: pass
headline: Objects in the path made no measurable difference - the 27 double taps at angles with objects scored a median 5 deg error, all within +/-30 deg (same angles in T098 with a clear table, 4.5 deg, all within +/-30 deg). Overall far 7 deg median, 33/36 within +/-30 deg, none over 45 deg. The remaining error is a repeatable direction bias at 240-300 deg (+14 to +43 deg) introduced by the 15 % shared threshold, not by the objects; equalising disc sensitivity does not remove it.
---

## Aim
Do everyday objects on the table (plates, glasses, cutlery, a phone - as in the calibration-tap pairing flow, where phones lie on the table) affect pen-tap direction finding? Far taps only (40-50 cm), with objects between the puck and the tap spot at most angles and a few clear angles as a control.

## Setup
C19, puck at the centre of the MDF plank, rot 0. `placement.py --rot 0 --pos mdf_centre --tools pen --dists far --config C19 --min-gap 180 --sharp-gate 50 --tags "surface=mdf objects=all_except_0_120_240"`: 12 angles x far x soft, medium, hard = 36 double taps. First run with onset v3 live (shared threshold 15 % of the tap's peak, `analysis/common.py`). Code files-949d2b338f, firmware cap-1.7a. Data: `C:\IoT\research\T099_place_mdf_centre_rot0\`.

## Procedure
36 double taps in sweep order (40 events including rejections).

## Physical observations
User: angles 0, 120 and 240 deg kept clear; every other angle had objects in front of the tap spot. A phone lay next to the tap spot at 30 deg. Layout photo below: five plates, four glasses and several knives and forks placed roughly 20-40 cm from the puck, plus the USB cable across the plank. Which object sat at which angle, and where 0 deg points in the photo, were not recorded.

![Table layout for T099 (from above)](objects_layout.png)

## Results
Gate: 4 events rejected (10, 11, 27, 33) at 11-21 mV above 2 kHz. Real taps with no 2nd tap found: events 16, 17 (120 deg), 29, 30 (240 deg), 32 (270 deg).

| | Value |
|---|---|
| Double taps / median error (v3) | 36 / 7 deg |
| Within +/-20 / +/-30 deg / over 45 | 31 (86 %) / 33 (92 %) / 0 |
| Tap 1 vs tap 2 disagreement | median 1 deg, max 22 deg |

Objects vs clear (median error / within +/-30 deg):
| Angles | T099 (objects at the 9 angles) | T098 far (whole table clear) |
|---|---|---|
| 30, 60, 90, 150, 180, 210, 270, 300, 330 (objects) | **5 deg / 27 of 27** | 4.5 deg / 28 of 28 |
| 0, 120, 240 (clear in both) | 18 deg / 6 of 9 | 9 deg / 9 of 9 |

Per-angle median error, same raw taps scored with v2 and v3 (far):
| Angle | 0 | 30 | 60 | 90 | 120 | 150 | 180 | 210 | 240 | 270 | 300 | 330 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| T098 v2 | +15 | +3 | +20 | -12 | -72 | +5 | -42 | -17 | -19 | -12 | -52 | -11 |
| T098 v3 | -3 | -7 | -7 | -1 | +1 | +1 | -1 | -5 | **+27** | **+16** | **+17** | -4 |
| T099 v2 | +7 | +40 | -1 | -15 | -60 | -87 | +13 | -132 | -32 | -78 | -44 | -58 |
| T099 v3 | -13 | -7 | -5 | +1 | -8 | +1 | +4 | +6 | **+43** | **+14** | **+19** | +1 |
(per tap; per double tap the T099 v3 medians are 0: -12, 240: +43, 270: +15, 300: +20.)

Why 240-300 deg: under v3, disc B's onset is picked 60-140 us late for these taps (residual against a 615 m/s plane wave), because B is the furthest disc and its early peak is about half of A's and C's (e.g. 300 deg T098: A / B / C 438 / 286 / 502 mV), so it takes longer to reach a threshold set by the strongest disc.

Fixes tried on T095-T099 (no new taps; for each run, disc gains taken from the other runs only):
| Picker | Near: median / within +/-30 / over 45 | Far: median / within +/-30 / over 45 |
|---|---|---|
| v3 (15 % shared) | 13 deg / 91 % / 3 of 102 | 8 deg / 91 % / 0 of 141 |
| v3 after equalising disc sensitivity (A / B / C 1.03 / 0.90 / 1.08) | worse in every run | worse; T098 300 deg +45 deg |
| Per-disc threshold, 10-30 % of each disc's own peak | 15-23 deg / 66-76 % / 6-21 | 13-18 deg / 66-77 % / 9-16 |

## Analysis
Plates, glasses, cutlery and a phone between the puck and the tap made no measurable difference to far pen taps: the angles with objects scored the same as with a clear table. Limits: three double taps per angle, object positions per angle not recorded, a single layout, objects kept away from the puck's feet.
The clear angles did worse, but not because of the objects: 240, 270 and 300 deg carry the same bias in T098 (clear table) and T099. It appears only with the v3 picker, which is steady but biased there, whereas v2 was erratic. The cause is geometric: for taps from that side, disc B receives about half the amplitude of A and C, so with one shared threshold its onset comes late. The discs themselves are almost equally sensitive on this mount (B about 10 % weaker overall), which is why equalising them does nothing; per-disc thresholds remove the amplitude effect but bring back large errors, because a weak disc's threshold falls low enough to catch early noise again. A bias that is fixed per direction is what a calibration correction handles: a rough check correcting T099 with T098's per-angle medians leaves every far angle within +/-16 deg (240 deg +43 -> about +16, 270 deg -> about 0, 300 deg -> about +4) - an estimate from medians, not a proper held-out test.
v3 also made the two taps of a double agree much more closely (median 1 deg, against 3-7 deg with v2 in T095-T098).

## Decision & next
- Objects on the table: no action needed for the demo.
- Keep onset v3 unchanged; no equalisation.
- Correct the per-direction bias in the calibration step of the phone pairing (measured angle -> true angle from a few calibration taps), and test it on held-out taps.
- Next: connect the phones (calibration-tap pairing), in a new chat.

## Notes (user)
<!-- User's own section. Claude never edits anything here. -->
