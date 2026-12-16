---
id: T083
title: Frame lifted and put back in the same place - does the T082 model still work?
date: 2026-12-10
config: C16
status: pass
headline: After lifting and reseating the frame, the T082 model still scores 83 % within +/-30 deg (median 7 deg) - first mount to survive a reseat (earlier remounts 26-47 %). The misses are almost all at 240 deg (C side). Calibration on the new placement: 100 %. Peaks rose 15-33 % (max 1216 mV, still below 1.5 V).
---

## Aim
The real reliability test for the new discs and frame: every earlier mount failed after being moved and put back (T071-T076: 26-47 % within +/-30 deg). Only reseating changes here; rotation is left for T084 so the two effects can be separated.

## Setup
C16 unchanged (F1 on A, F3 on B, F2 on C; 500 g taped to the frame). Frame lifted off the table and put back "pretty much the same spot" on the paper template, not rotated. Command as T082 with the added tag `reseat=1`. Code and firmware as T082. Data: `C:\IoT\research\T083_frame_farnell_reseat\`.

## Procedure
Knuckle double taps, 5 at each of 0, 60, 120, 180, 240, 300 deg, 12 cm from the centre. 30 events, none flagged.

## Physical observations
User: lifted it and put it back in pretty much the same spot. Nothing else reported.

## Results
Pre-set criteria:
| Criterion | Result | |
|---|---|---|
| T082 model on T083 >= 80 % within +/-30 deg | **83 %** per double tap, median 7 deg (tap 1 alone 87 %) | pass |
| One-tap-per-spot calibration >= 90 % | **100 %** (all 5 choices) | pass |
| Channel medians within 1/2-2x of T082 | tap 1 A / B / C 527 / 279 / 590 mV vs 402 / 243 / 444 (x1.31 / 1.15 / 1.33) | pass |

Other results:
| | T082 | T083 |
|---|---|---|
| Real 2nd taps | 30/30 | 30/30 |
| Ringing died (median, within 200 ms) | 166 ms, 23/29 | 175 ms, 20/27 (max 417 ms) |
| Max peak A / B / C | 719 / 388 / 896 mV | 1216 / 467 / 1010 mV |
| Same-run model, leave-one-event-out | 100 % (2 deg) | 100 % (1 deg) |
| Reverse transfer T083 -> T082 | - | 83 % (median 6 deg) |
| T082 + 1 double tap per spot from T083 | - | 98 % (mean of 5) |
| Plane-wave, untrained, combined | median 18 deg, 16/30 within +/-20 | median 23 deg, 11/30 within +/-20 |

Cross-run model per spot (median smooth angle, T082 -> T083): 0: 3, 60: 61, 120: 112, 180: 191, **240: 282**, 300: 297. Reverse (T083 -> T082): **300: 249**, 240: 233, others within 7 deg.

Earlier remounts for comparison: T071 26-31 %, T075 67-72 %, T076 (moved and turned) 44-47 %.

![Typical event per spot after reseating](double_overview.png)

![Plane-wave angle estimate per double tap after reseating](angles.png)

## Analysis
This is the first mount that keeps working after being lifted and put back: a model trained before the move scores 83 % afterwards, in both directions, against 26-72 % for the earlier remounts. Nothing else on the rig changed, so the discs stuck under the feet plus the rigid frame and taped mass give far more repeatable contact than the per-leg loads and loose discs did.
The errors are not spread evenly. Five spots transfer within ~10 deg; the C-side spots 240 and 300 get mixed up (240 read as ~282, and the reverse model reads 300 as ~249). The C side was already the weak side in T082's untrained timing (B early, C late), and in this run the first-arriving disc at 240 varied between A, B and C. So disc F2 (channel C) or its foot may be seated less consistently than the other two. With one calibration double tap per spot in the new position the model is back to 98-100 %, which is how the calibration-tap pairing works anyway.
All three peaks rose by 15-33 % after the reseat. Reseating may have loaded the feet slightly differently, or the taps may simply have been harder. A peaked at 1216 mV, so headroom to 1.5 V is now only ~1.2x for the hardest taps.
The untrained plane-wave estimate moved a lot (0 deg spot: -12 -> +32 deg) while the learned model transferred, confirming again that raw timing is the fragile cue.
Limits: one reseat, same spot on the template, one table, knuckle taps, six spots 60 deg apart.

## Decision & next
- The new discs + frame are the first setup that survives a reseat without recalibration (83 %); recalibrating after placement gives ~100 %. Treat calibration on placement as part of the design, not a workaround.
- Check F2's foot (channel C): is the disc centred, is the tape flat, does that foot rock? Fix before the rotation test if anything is loose.
- Watch headroom: if any tap reaches ~1.4 V in later runs, lower the gain on A (47 kOhm -> 33 kOhm gives x4.3).
- T084: lift, turn the frame and template together by a recorded angle, repeat. Tests orientation on the same table (grain, table supports), separately from seating.

## Notes (user)
<!-- User's own section. Claude never edits anything here. -->
