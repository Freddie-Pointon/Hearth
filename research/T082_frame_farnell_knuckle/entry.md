---
id: T082
title: First run on the printed frame with the new Farnell discs - six-spot knuckle double taps
date: 2026-12-10
config: C16
status: pass
headline: All four pre-set criteria met - 30/30 double taps, ringing dies at a median 166 ms, max 896 mV (no clipping), channel medians within 1.8x (T080 2.8x). A model trained within the run scores 100 % (median 2 deg), and calibrating with one double tap per spot gives 98 % within +/-30 deg (T080 70 %). The untrained plane-wave estimate is still biased on the C side (median 18 deg, up to -112 deg at 240).
---

## Aim
First test of the new Farnell discs (T081) in the product: discs stuck under the feet of the 3D-printed frame with a 500 g mass taped on. Repeats the T080 six-spot knuckle test, using T080's acceptance criteria for the first printed-frame run, plus a new check that the three channels are matched within 2x.

## Setup
C16: F1 on A, F3 on B, F2 on C; 10 cm triangle; discs on double-sided tape under the feet; 500 g taped to the frame; LED ring not fitted; same dining table. Pre-run 10 s diag clean (see C16 baseline). Command: `py tap.py frame_farnell_knuckle "angle=0 dist=12 tool=knuckle side=10 chA=F1 chB=F3 chC=F2 load=frame500:5" … (0, 60, 120, 180, 240, 300 deg) --double --thr 40 --config C16`. Code files-2007aa8a93, firmware cap-1.7a. Data: `C:\IoT\research\T082_frame_farnell_knuckle\`.

## Procedure
Knuckle double taps, 5 at each of six spots 12 cm from the centre, 60 deg apart (0 = A, anticlockwise from above), using the paper template marks. 30 events, none flagged.

## Physical observations
None reported. Before the run the user confirmed the mass is taped firmly to the frame and the discs are well stuck to the feet.

## Results
Pre-set criteria:
| Criterion | Result | |
|---|---|---|
| Real 2nd taps >= 28/30 | 30/30, gap 214-278 ms, no false 2nd triggers | pass |
| Ringing dies within ~200 ms | median 166 ms (n = 29; 23/29 within 200 ms, max 240 ms); T080 154 ms | pass |
| No channel above 1.5 V | max A / B / C 719 / 388 / 896 mV (tap 1) | pass |
| Channel medians within 2x | tap 1 A / B / C 402 / 243 / 444 mV, max/min 1.83 (T080: 170 / 482 / 184, 2.8x) | pass |

Direction:
| Method | T082 | T080 (board, old discs) |
|---|---|---|
| Learned model, same run, leave-one-event-out (`py -m analysis.tap_model --loeo T082`) | 100 % per double tap within +/-30 deg, median 2 deg (per tap 98 %) | 93 % (tap 1) |
| Calibration: 1 double tap per spot, test on the rest, mean of 5 | **98 %** within +/-30 deg (100, 100, 100, 92, 96), median 7 deg | 70 % (T077 per-leg: 78 %) |
| Plane-wave, untrained, combined | median 18 deg, 16/30 within +/-20 deg, nearest-disc sector 15/30 | median 46 deg |
| Plane-wave per spot (median error) | 0: -12, 60: +16, 120: -10, 180: **-83**, 240: **-112**, 300: **-57** | - |
| Tap 1 vs tap 2 disagreement | median 4 deg, max 110 deg | - |

Pico processing lag 11 ms per event, no FIFO overflow or ring overrun.

![Typical event per spot on the frame](double_overview.png)

![Plane-wave angle estimate per double tap](angles.png)

## Analysis
The frame with the new discs passes everything T080 set for the first printed-frame run. Peaks on A and C are more than twice T080's (402 / 444 vs 170 / 184 mV), consistent with the smaller-capacitance discs giving more voltage per unit of charge, yet still well below clipping. B (F3) is the weakest channel but within 2x, whereas on the board the old P4 was 2.8x the others. Ringing and double-tap detection are as good as with the mass taped on the board.
A learned model separates the six spots almost perfectly, and one calibration double tap per spot is enough (98 %, vs 70-78 % on the board and per-leg rigs). That matters for the product, because calibration-tap pairing relies on exactly this.
The untrained plane-wave estimate is good on the A-B side (errors of 10-16 deg) but pulled towards B for spots on the C side, and at 240 deg B usually arrives before C even though C is nearest. Comparing mirror-image spot pairs gives rough per-channel timing offsets relative to A of about 120 us early on B and about 100 us late on C. Likely causes: a soft or late onset on C, differences in how each disc sits on its tape, or wave speed changing with the grain direction (the table grain was along the A-C axis in C11; C16's orientation was not recorded). The learned model absorbs fixed offsets like these, so they only matter for untrained estimates.
Limits: six spots 60 deg apart are an easy classification task; a single run, one table, knuckle only. The model has not yet been tested after the frame is lifted and put back, which is where every earlier mount failed (T071-T076: 26-47 %). This run cannot separate the effect of the new discs from the effect of the new frame.

## Decision & next
- C16 accepted: keep F1-F3 and the frame as they are; gain unchanged (no clipping).
- T083 (the real reliability test): lift the frame, put it back on the template and repeat the same six spots. Pre-set criteria: T082 model on T083 >= 80 % within +/-30 deg (earlier remounts 26-47 %), one-tap-per-spot calibration >= 90 %, channel medians within 1/2-2x of T082.
- Later: in-between spots (30, 90, ... 330) to test the smooth angle away from trained spots, and finger taps.
- Record the frame's orientation to the grain in the next config.

## Notes (user)
<!-- User's own section. Claude never edits anything here. -->
