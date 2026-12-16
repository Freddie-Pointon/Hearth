---
id: T108
title: Surface sweep 2b - oak table, other side of the table, pen double taps at 25 cm, no calibration
date: 2026-12-15
config: C21
status: fail
headline: Same oak table, other side - much better than T106 but still short of the bar - median error 16.5 deg (T106 36), 30/36 double taps within +/-30 deg, 6 over 45 (all at 0 and 60 deg, out by -55 and +82 deg). Where Hearth sits on the table changes the error pattern, so grain is not the only cause. Only 22/36 double taps detected, because the second tap came later than the 400 ms window
---

## Aim
Repeat of T106 on the same oak table, with Hearth on the other side of the table (user's choice after T106 failed): is the oak failure a property of the wood everywhere, or of where Hearth sat?
Working pass bar (as T105): >= 90 % within +/-30 deg and none over 45 deg.

## Setup
C21, oak table, other side from T106, rot 0. Same command as T106 (`placement.py --rot 0 --pos oak_centre --tools pen --dists 25 --min-gap 180 --sharp-gate 50 --config C21 --tags "surface=oak"`), so the data is tagged pos=oak_centre although Hearth was not in the T106 spot. 36 double taps at 25 cm. Firmware cap-2.1. Data: `C:\IoT\Research\T108_place_oak_centre_rot0\`.
Not recorded yet: where exactly Hearth sat in T106 and T108, grain direction relative to foot A in each, board joints, table size.

## Procedure
36 double taps in sweep order, 38 events including 2 gate rejections.

## Physical observations
User: tried the other side of the oak table.

## Results
| | T108 (other side) | T106 (first spot) |
|---|---|---|
| Median error | 16.5 deg | 36 deg |
| Within +/-20 / +/-30 deg / over 45 | 22 / 30 / 6 | 10 / 15 / 11 |
| Right nearest-disc sector | 30 / 36 | 23 / 36 |
| Tap 1 vs tap 2 disagreement | median 1, max 18 deg | median 2, max 34 deg |
| Double taps detected | 22 / 36 | 36 / 36 |
| Detected gaps tap 1 -> tap 2 | 219-312 ms | 217-297 ms |

Combined estimate per double tap (deg):
| True | 0 | 30 | 60 | 90 | 120 | 150 | 180 | 210 | 240 | 270 | 300 | 330 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Estimates | 305, 305, 308 | 44, 44, 33 | 142, 141, 143 | 114, 114, 114 | 143, 141, 139 | 157, 151, 154 | 162, 161, 165 | 193, 200, 201 | 233, 236, 235 | 260, 259, 259 | 291, 293, 284 | 306, 309, 302 |
| Median error | -55 | +14 | +82 | +24 | +21 | +4 | -18 | -10 | -5 | -11 | -9 | -24 |

![Estimated vs true angle (automatic plot)](angles.png)

## Analysis
Moving Hearth to the other side of the same table halved the median error and removed the collapse onto two directions seen in T106: from 120 to 330 deg the estimates now run in order, mostly within +/-25 deg. The failures are concentrated at two angles: 0 deg reads about 306 deg (the same as 330 deg) and 60 deg reads about 142 deg (the same as 120 deg, and beyond 90 deg's 114). Those pairs cannot be told apart by any calibration, so this spot also fails the bar - but for two directions, not most of the circle.
Because the same wood gave very different patterns in two places, the oak failure is not only a uniform grain effect (which would look the same wherever Hearth sits, for the same grain direction). Local structure under or near Hearth - board glue joints, the frame or legs, the table edge - or a different grain direction relative to foot A must matter too. This cannot be separated without the positions and grain directions of the two runs.
Detection: the 14 missed double taps are almost all the 2nd and 3rd (medium, hard) taps of the 60-300 deg blocks. In five of them checked (events 8, 11, 18, 31, 35) the high-pass envelope shows no second tap anywhere in the 450 ms record, and the detected gaps were longer here (up to 312 ms), so the second tap most likely came after the 400 ms window - a tapping-rhythm issue on this run, not the detector missing a tap that was there. The gate rejected 2 extra low-energy events and no real tap.
Limits: one extra spot, positions and grain not recorded, 3 double taps per angle, 25 cm only.

## Decision & next
- Report oak as position-dependent: 36 deg median in one spot, 16.5 deg in another; both fail the bar.
- Record both Hearth positions on the oak table (sketch or photo), grain direction relative to foot A in each, and any board joints.
- Next: MDF control sweep at 25 cm to close the session.

## Notes (user)
<!-- User's own section. Claude never edits anything here. -->
