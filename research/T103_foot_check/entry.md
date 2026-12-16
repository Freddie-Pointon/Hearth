---
id: T103
title: Foot check after the LED ring change - did any disc or foot move?
date: 2026-12-15
config: C21
status: pass
headline: Nothing appears to have moved - the tapped foot's disc was the largest in both taps of all 8 double taps, and the peak-ratio scores match T101 (A 4.20-6.75 vs 3.25-6.40, C 2.71-3.25 vs 2.58-3.15); B scored higher (6.13-7.97 vs 3.76-5.64) with weaker, reached-over taps
---

## Aim
Quick mechanical check before the surface sweep. The LED ring was changed (C20 -> C21), and a diag only shows the electronics, not whether a disc or foot shifted. Repeat T101's foot taps and check that each foot still drives its own disc as before.

## Setup
C21 (new LED ring, recalibrated: LED 18 at 0 deg, LED 10 at 120 deg confirmed; LED0_DEG 270, LED_DIR -1). Hearth at the MDF centre. Diag before the test reported good by the user (values not recorded). Firmware cap-2.1, code files-4fbff61817.
Command: `py tap.py foot_check "foot=A tool=finger:3" "foot=B tool=finger:3" "foot=C tool=finger:3" --double --thr 30 --min-gap 180 --config C21` (sharpness gate off, as T101). Data: `C:\IoT\Research\T103_foot_check\`.

## Procedure
3 finger double taps on top of each foot (A, B, C). The user says T101's foot taps were also finger taps, although T101's data is tagged tool=pen.

## Physical observations
User: had to reach over to foot B, so those taps were likely weaker.

## Results
9 events, 8 double taps (event 8, foot C, no second tap found).

Score = largest disc peak / second-largest, geometric mean over tap 1 and tap 2 (as T101):

| Foot | Double taps | Tapped disc largest (both taps) | Score T103 | Score T101 | Tap 1 largest peak (mV) |
|---|---|---|---|---|---|
| A | 3 | 3/3 | 4.20-6.75 | 3.25-6.40 | 635-1633 |
| B | 3 | 3/3 | 6.13-7.97 | 3.76-5.64 | 291-697 |
| C | 2 | 2/2 | 2.71-3.25 | 2.58-3.15 | 342-386 |

All 8 double taps score above the 2.15 foot-gesture threshold.

## Analysis
Feet A and C behave as in T101: same disc on top, scores in or just above T101's ranges, and foot C again gives the smallest ratios (disc A picks up 146-218 mV of a C-foot tap). Foot B scored higher than in T101, with lower peaks (291-697 vs 388-782 mV), which fits the weaker reached-over taps rather than a moved disc: a shifted or loosened disc would be expected to lower its own ratio or lose the top spot, not raise it. Nothing here suggests a disc or foot moved during the LED change.
Limits: 8 double taps; this checks how each foot couples to its own disc, not the timing between discs, so the MDF control sweep at the end of the session is the full check against T098.
Side note for the foot gesture: two foot-B taps had tap 1's largest peak near or below the gesture's 300 mV minimum (291 and 310 mV), so weak reached-over foot taps could be missed by that rule.

## Decision & next
- Treat Hearth as unchanged mechanically; go to the surface sweep (first new table).
- Finish the session with one MDF sweep as the drift / remount control against T098.

## Notes (user)
<!-- User's own section. Claude never edits anything here. -->
