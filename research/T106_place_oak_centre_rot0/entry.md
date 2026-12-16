---
id: T106
title: Surface sweep 2 - oak table with grain, pen double taps at 25 cm, no calibration
date: 2026-12-15
config: C21
status: fail
headline: Plain TDOA fails on the grained oak table - median error 36 deg, only 15/36 double taps within +/-30 deg, 11 over 45 deg. Estimates collapse onto two directions (about 50-60 and 220-235 deg) and are out of order in places, so even a calibration that maps each table's angles cannot recover them (best held-out correction: median 21 deg, 9 over 45). Detection itself was fine: 36/36 double taps found
---

## Aim
Surface sweep, table 2: does the same TDOA code (onset v3, no calibration) work on a solid oak table with visible grain? Grain was expected to be the hardest case, because waves in wood travel faster along the grain than across it, which a plane-wave model with one speed for all directions does not allow for.
Working pass bar (as T105): >= 90 % within +/-30 deg and none over 45 deg.

## Setup
C21, Hearth at the centre of the oak table, rot 0. `placement.py --rot 0 --pos oak_centre --tools pen --dists 25 --min-gap 180 --sharp-gate 50 --config C21 --tags "surface=oak"`: 12 angles x soft, medium, hard = 36 double taps at 25 cm (same distance as T105). Firmware cap-2.1. Data: `C:\IoT\Research\T106_place_oak_centre_rot0\`.
Not recorded yet: grain direction relative to 0 deg (foot A), thickness, finish, size, whether the top is solid or veneer and whether it is made of several glued boards (and where the joints run).

## Procedure
36 double taps in sweep order, 38 events including 2 gate rejections.

## Physical observations
None given.

## Results
| | Value |
|---|---|
| Double taps detected | 36 / 36 |
| Gate rejections | 2 extra events, no real tap rejected |
| Median error | 36 deg |
| Within +/-20 / +/-30 deg / over 45 | 10 / 15 / 11 (of 36) |
| Right nearest-disc sector | 23 / 36 |
| Tap 1 vs tap 2 disagreement | median 2 deg, max 34 |

Combined estimate per double tap (deg):
| True | 0 | 30 | 60 | 90 | 120 | 150 | 180 | 210 | 240 | 270 | 300 | 330 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Estimates | 36, 52, 52 | 46, 51, 51 | 64, 64, 63 | 82, 68, 59 | 72, 78, 84 | 203, 203, 205 | 224, 230, 229 | 218, 225, 236 | 223, 222, 223 | 230, 232, 231 | 261, 268, 277 | 54, 54, 59 |
| Median error | +52 | +21 | +4 | -22 | -42 | +53 | +49 | +15 | -17 | -39 | -32 | +84 |

Can a per-table correction fix it? A 2 x 2 linear map (stretch along one axis, the simplest model of grain) fitted to the other 11 angles and tested on the held-out angle:
| Table | Raw: median / within +/-30 / over 45 | Corrected (held-out): median / within +/-30 / over 45 | Map stretch ratio |
|---|---|---|---|
| Oak (T106) | 36 deg / 15 of 36 / 11 | 21 deg / 22 of 36 / 9 | 4.3 |
| IKEA desk (T105) | 11 deg / 35 of 36 / 1 | 8 deg / 35 of 36 / 0 | 1.1 |

![Estimated vs true angle (automatic plot)](angles.png)

## Analysis
The two taps of each double agree closely (median 2 deg), so the estimates are repeatable - the problem is where they land, not noise. They collapse onto two roughly opposite directions: true 330-60 deg all read 46-64 deg, and true 180-270 deg all read 218-236 deg, with jumps where the true direction passes about 135 and 315 deg. That is what a strongly direction-dependent wave speed does to a model that assumes one speed: the fitted stretch is 4.3 on oak against 1.1 on the desk, with the jumps (the fast direction, presumably along the grain) near 135 / 315 deg and the collapse onto the slow direction near 45 / 225 deg. This is a prediction from the data, to check against the real grain direction.
A plain stretch does not explain everything: within each cluster the estimates are partly out of order (180, 210, 240 and 270 deg read about 228, 226, 223 and 231 deg), so no correction that maps each estimate back to one angle can separate them. That is why even the held-out linear correction only reaches 21 deg median with 9 over 45. Glue joints between boards, or the table's frame and legs, could add to this but were not recorded.
Detection and the noise gate were unaffected by the grain: every double tap was found and no real tap was rejected.
For the evaluation this gives a clear limit: the TDOA method works on isotropic board (MDF plank, IKEA desk) but not on this grained hardwood, matching the earlier choice (12 Dec) to develop on a table without grain. Limits: one oak table, one placement, 25 cm only, table construction not recorded.

## Decision & next
- Report as a failure case and a stated limit of plain TDOA: grained solid wood.
- Record the oak table's grain direction (relative to foot A), thickness, finish, size and board joints, to check the predicted fast axis (about 135 / 315 deg).
- Possible future work (not tested): direction from disc amplitudes as well as timing, or a learned per-table calibration with amplitude features.

## Notes (user)
<!-- User's own section. Claude never edits anything here. -->
