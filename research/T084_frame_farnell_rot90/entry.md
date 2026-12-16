---
id: T084
title: Frame and template turned 90 deg on the table - does direction still work?
date: 2026-12-10
config: C16 (rot=90)
status: pass
headline: Must-pass met - one calibration double tap per spot gives 100 % within +/-30 deg in the new orientation. But models from the old orientation do not carry over (T082 -> 53 %, T083 -> 27 %, both -> 20 %), and adding old-orientation data to the new calibration makes it worse (82 %). Orientation on the table matters, so calibration on every placement is required, replacing (not adding to) old data.
---

## Aim
After T083 showed the frame survives a reseat: does the direction model survive the puck being turned on the same table? Turning changes how the tap waves reach each disc (grain direction, table supports and edges) while the disc seating stays as repeatable as in T083. Previous rotation test: T076, 44-47 %.

## Setup
C16 (F1 on A, F3 on B, F2 on C; 500 g taped to the frame), lifted and turned together with the paper template by 90 deg anticlockwise seen from above, legs in the template holes, so angles stay relative to the frame (0 = A). Tag `rot=90`. Code and firmware as T082. Data: `C:\IoT\research\T084_frame_farnell_rot90\`.

**Label correction:** event 20 (tagged angle=180) was actually tapped at 240 deg (user). The raw tags are left unchanged; the analysis below relabels it as 240 (so 180 has 4 events, 240 has 6). For scripts that cannot relabel, use `--skip T084:20`.

## Procedure
Knuckle double taps at 0, 60, 120, 180, 240, 300 deg, 12 cm from the centre, 5 per block; 30 events, none flagged.

## Physical observations
User: last double tap of the 180 block was made at 240 by accident. Nothing else reported.

## Results
Pre-set criteria:
| Criterion | Result | |
|---|---|---|
| Must pass: one-tap-per-spot calibration >= 90 % | **100 %** (all 5 choices), median error 8 deg | pass |
| Informative: T082 + T083 model on T084 >= 80 % | **20 %** (median error 58 deg) | not met - orientation matters |

Transfer from the old orientation (per double tap within +/-30 deg; median predicted angle per true spot):
| Trained on | Score | 0 | 60 | 120 | 180 | 240 | 300 |
|---|---|---|---|---|---|---|---|
| T082 | 53 % (25 deg) | 336 | **184** | **194** | 217 | 224 | 283 |
| T083 | 27 % (45 deg) | 343 | **174** | **197** | 221 | 215 | **237** |
| T082 + T083 | 20 % (58 deg) | **308** | **186** | **213** | 233 | 242 | **233** |
| T082 + T083 + 1 calibration tap per spot from T084 | 82 % (mean of 5: 67-92 %) | | | | | | |
| T084 alone, 1 calibration tap per spot | **100 %** | | | | | | |
| T084 leave-one-event-out | 100 %, median 2 deg | | | | | | |

Other results:
| | T082 | T083 (reseat) | T084 (turned 90) |
|---|---|---|---|
| Real 2nd taps | 30/30 | 30/30 | 30/30 |
| Ringing died, median (within 200 ms) | 166 ms (23/29) | 175 ms (20/27) | 136 ms (28/30, max 211) |
| Tap 1 median peak A / B / C (mV) | 402 / 243 / 444 | 527 / 279 / 590 | **254** / 219 / 577 |
| Max peak (mV) | 896 (C) | 1216 (A) | 1317 (C) |
| Plane-wave, untrained: median error, within +/-20, right sector | 18 deg, 16/30, 15/30 | 23 deg, 11/30, 14/30 | 16 deg, 16/30, **25/30** |

![Typical event per spot after turning 90 deg](double_overview.png)

![Plane-wave angle estimate per double tap after turning 90 deg](angles.png)

## Analysis
In the new orientation the system works as well as ever once calibrated: one double tap per spot gives 100 %, and leave-one-out 100 %. Detection and ringing are, if anything, better (ringing 136 ms).
What does not survive is a model from the old orientation. 60 and 120 deg are read as ~180-200 deg by every old model, so the relationship between tap features and direction has changed, not just shifted by a constant. Adding the old-orientation data to fresh calibration taps pulls the answer back towards the old mapping (82 % vs 100 % with the calibration taps alone). Calibration therefore has to replace the stored model when the puck is placed, not top it up.
Since T083 showed that seating is now repeatable, the change has to come from the table: wave speed differing with the grain direction, and the table's supports and edges now sitting differently relative to each disc. Disc A's median peak halved (527 -> 254 mV) while C stayed the same, which points at A's foot now sitting on a different part of the table structure. Interestingly the untrained plane-wave estimate got better in this orientation (right sector 25/30 vs 14-15/30), consistent with the timing bias in T082-T083 coming from the table rather than the discs.
One rotation cannot separate grain from table position. Limits: one table, one 90 deg turn, knuckle taps, six spots 60 deg apart; event 20 relabelled from the user's report.

## Decision & next
- Hardware accepted: C16 (new discs, frame, taped mass) gives repeatable seating (T083) and works in any orientation once calibrated (T084).
- Design rule for the IoT system: run calibration on every placement and replace the stored model; never merge data from a previous placement. Calibration-tap pairing does exactly this, because each phone's pairing tap is a calibration tap at that phone's direction. If the puck is moved, every phone must re-pair (or the puck asks for a fresh round of pairing taps).
- A general model that works without calibration would need many orientations and tables (build-log estimate ~15-20 surfaces); out of scope before 16 Dec.
- Suggest stopping hardware characterisation here and starting IoT step 1 (laptop hub + phone page streaming one phone's mic), which is not started.

## Notes (user)
<!-- User's own section. Claude never edits anything here. -->
