---
id: T107
title: Surface sweep 3 - granite worktop, pen double taps at 25 cm, no calibration
date: 2026-12-15
config: C21
status: fail
headline: Plain TDOA fails on granite - median error 45 deg, 14/36 double taps within +/-30 deg, 18 over 45 deg; estimates only cover about half the circle (49-210 deg). Waves cross Hearth about 6x faster than on the desk (fitted 2100 vs 340 m/s) and the taps arrive about 10x weaker (peaks 70-121 vs 860-1030 mV), so the true time differences (at most about 50 us) are no bigger than the onset-picking errors. Detection was fine: 35/36 double taps found
---

## Aim
Surface sweep, table 3: does the same TDOA code (onset v3, no calibration) work on a granite worktop? Stone was expected to be hard for a different reason from oak: it is stiff and heavy, so the time differences between the discs shrink and the signals get weaker.
Working pass bar (as T105): >= 90 % within +/-30 deg and none over 45 deg.

## Setup
C21, Hearth at the centre of the granite top, rot 0. `placement.py --rot 0 --pos granite_centre --tools pen --dists 25 --min-gap 180 --sharp-gate 50 --config C21 --tags "surface=granite"`: 12 angles x soft, medium, hard = 36 double taps at 25 cm (as T105, T106). Firmware cap-2.1. Data: `C:\IoT\Research\T107_place_granite_centre_rot0\`.
Not recorded yet: thickness, size, support (cabinets / frame), wall, sink or hob cutouts and joints.

## Procedure
36 double taps in sweep order, 36 events (no gate rejections).

## Physical observations
None given.

## Results
| | Value |
|---|---|
| Double taps detected | 35 / 36 (one 270 deg tap with no second tap) |
| Gate rejections | 0 |
| Median error | 45 deg |
| Within +/-20 / +/-30 deg / over 45 | 9 / 14 / 18 (of 36) |
| Right nearest-disc sector | 21 / 36 |
| Tap 1 vs tap 2 disagreement | median 2 deg, max 148 (300 deg) |
| Ringing died after | 21-57 ms (desk 89-219, oak 41-176) |

Combined estimate per double tap (deg):
| True | 0 | 30 | 60 | 90 | 120 | 150 | 180 | 210 | 240 | 270 | 300 | 330 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Estimates | 51, 52, 49 | 104, 104, 104 | 89, 102, 88 | 101, 92, 96 | 114, 113, 117 | 151, 149, 150 | 157, 157, 156 | 171, 169, 169 | 190, 193, 189 | 210, 198, 202 | 104, 104, 178 | 139, 133, 139 |
| Median error | +51 | +74 | +29 | +6 | -6 | 0 | -23 | -41 | -50 | -68 | +164 | +169 |

The three surfaces side by side (all at 25 cm; fitted from all taps with the model slowness = isotropic term + constant per-disc timing offset):
| | IKEA desk (T105) | Oak (T106) | Granite (T107) |
|---|---|---|---|
| Fitted wave speed | 343 m/s | 237 m/s | 2114 m/s |
| Largest possible lag across the 10 cm triangle (side / speed) | about 290 us | about 420 us | about 47 us |
| Median tap peaks A / B / C | 1034 / 857 / 919 mV | 199 / 245 / 198 mV | 121 / 106 / 70 mV |
| Fitted constant timing offset A / B / C | -22 / +42 / -21 us | +34 / -31 / -3 us | +20 / -32 / +12 us |
| Offset size relative to the real signal | 0.25 | 0.15 | **1.18** |
| Raw: median / within +/-30 / over 45 | 11 deg / 35 / 1 | 36 deg / 15 / 11 | 45 deg / 14 / 18 |
| Offset removed (held-out angle): median / within +/-30 / over 45 | 7 deg / 34 / 0 | 34 deg / 14 / 14 | 20 deg / 22 / 11 |
| Offset + stretch removed (held-out): median / within +/-30 / over 45 | 10 deg / 36 / 0 | 26 deg / 21 / 6 | 29 deg / 19 / 5 |

## Analysis
The two taps of a double mostly agree (median 2 deg), so again the readings are repeatable but wrong. On granite they are pulled towards disc B: every estimate lies between 49 and 210 deg, so no tap from the 220-360 deg side can ever be reported correctly.
The fit explains why. Granite carries the tap across Hearth about 6x faster than the desk, so the largest real time difference between two discs is only about 47 us (about 8 samples at 6 us). At the same time the taps arrive about 10x weaker, so the 15 % onset threshold sits at roughly 10-18 mV - about the noise level in the C20/C21 diag (12-18 mV) - and the picked onsets carry timing errors of tens of microseconds. A small constant per-disc offset (B picked about 30 us early) that hardly matters on the desk (0.25 of the signal) is larger than the whole real signal on granite (1.18). When that happens, the estimate cannot point away from the offset's direction, which is the half-circle seen in the results. At 300 deg the real signal and the offset almost cancel, so the two taps of one double point in opposite directions (177 vs 30 deg).
Removing a fitted offset helps (median 45 -> 20 deg held-out) but leaves 11 over 45 deg, because tap-to-tap timing scatter of a few samples is still a large fraction of the 47 us range. Making plain TDOA work on stone would need a bigger disc triangle, a faster ADC or stronger coupling - not a software calibration alone.
Detection and the noise gate still worked: 35/36 double taps found, and every real tap passed the sharpness gate.
Limits: one granite top, one placement, 25 cm only, construction not recorded; the fitted speeds are apparent speeds from this model, not measured material properties.

## Decision & next
- Report as the second failure case, with a different cause from oak: fast, heavy surfaces shrink the time differences below the onset-picking accuracy.
- Evaluation summary so far: plain TDOA works on uniform board (MDF, IKEA desk); fails on grained hardwood (direction-dependent speed) and on stone (time differences too small, weak signals). Detection and noise rejection held on all three.
- Next: MDF control sweep at 25 cm to close the session.

## Notes (user)
<!-- User's own section. Claude never edits anything here. -->
