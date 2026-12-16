---
id: T093
title: Placement data set 4/8 (repeat) - centre, rot 270
date: 2026-12-10
config: C18
status: partial
headline: Repeat of T092 after cleaning the disc faces. Disc A is fine this time, but disc C is weak for the whole run (tap 1 median A / B / C 257 / 293 / 94 mV; ~300 mV in T089-T091 and 322 in the pre-run check at ~0 deg). Only 112/144 double taps and 25 first taps not quiet. One tap at the wrong spot (event 37, tagged 90, tapped at 60) corrected in the analysis. Both 270 deg runs have a weak disc, so the table under the frame at this orientation is suspect. Included in the main results (also reported without it).
---

## Aim
Repeat placement 4 (centre, 270 deg) with a working disc A, so the data set has four clean centre orientations.

## Setup
C18 after the 17:12-17:28 disc checks (disc faces wiped; A's 100 nF gain capacitor replaced; A/C leads swapped and swapped back). Pre-run tap check (~0 deg, medium taps): own-disc peaks A 600, B 958, C 322 mV. `placement.py --rot 270 --pos centre --min-gap 180 --edge 60 90 120 240 270 300`. Data: `C:\IoT\research\T093_place_centre_rot270\`.

## Procedure
144 events in sweep order.

## Physical observations
User: the first knuckle near tap of the 90 deg block was actually at 60 deg (event 37; relabelled in `analysis/placement_model.py`).

## Results
| | T089 | T090 | T091 | T092 (A fouled) | **T093** |
|---|---|---|---|---|---|
| Tap 1 median A / B / C (mV) | 609 / 187 / 291 | 445 / 313 / 257 | 417 / 162 / 298 | 119 / 199 / 161 | **257 / 293 / 94** |
| Double taps | 142 | 142 | 142 | 136 | **112** |
| Tap 1 not quiet | 3 | 5 | 4 | 11 | **25** |
| Plane-wave median error | 26 deg | 25 deg | 26 deg | 33 deg | 31 deg |

C stayed at 65-124 mV (median per 24 events) from the start to the end of the run, so it did not degrade during it. The 32 missed 2nd taps are spread across tools and distances.

### Leave-one-placement-out over the four centre placements (T089, T090, T091, T093)
Per double tap within +/-30 deg; T092 not used. Script: `py -m analysis.placement_studies curve` (also `pairs`, `features`, `pairing`, `sweep`).
| Test placement | Raw | Normalised + augmented |
|---|---|---|
| T089 (0 deg) | 53 % | 49 % |
| T090 (90 deg) | 40 % | 56 % |
| T091 (180 deg) | 52 % | 59 % |
| T093 (270 deg) | 37 % | 44 % |
| **All** | 45 % (median 34 deg) | **52 % (median 28 deg)** |
| All except T093 as test | 48 % | 55 % |

Learning curve (mean over every test placement and training subset): 1 / 2 / 3 training placements -> normalised + augmented 49 / 52 / 52 %, raw 37 / 42 / 45 %.
Breakdown (normalised + augmented): knuckle 52 %, finger 52 %, near 57 %, far 48 %, knuckle near 56 %.
For comparison: same placement, other taps of the same type seen in training 94 % (T089); one calibration double tap per spot on the placement itself 98-100 % (T083, T084).

Domain randomisation (simulated variation added to the training features, 4 extra copies; `py -m analysis.randomisation_test`), leave-one-placement-out over the same four placements:
| Training data | Within +/-30 deg | Median error |
|---|---|---|
| Raw | 45 % | 34 deg |
| Normalised + augmented | **52 %** | 28 deg |
| Raw + random per-channel offsets (+/-200 us) and gains (x/2) per placement | 46 % | 35 deg |
| Norm + aug + per-tap jitter (+/-100 us, x/1.5) | 50 % | 30 deg |
| Norm + aug + wave-speed scale (x/1.3) per placement | 51 % | 29 deg |
| Norm + aug + all of the above per tap | 50 % | 31 deg |
None helps. Constant per-disc offsets and gains are already removed by the per-placement normalisation, and a global change in wave speed does not explain the gap either: what changes between placements is direction-dependent (how the table carries the wave to each foot at that orientation), which these simple perturbations do not model.

## Analysis
C was 322 mV in the check just before the run and ~94 mV during it, and in T092, the other run at 270 deg, a different disc (A) was weak. A disc that loses signal only at this orientation points at the table under the frame (a joint, dip or uneven patch under one foot) as well as at contamination of the disc faces. The weaker signals push some 2nd taps and soft taps closer to the 30 mV trigger, which explains the missed 2nd taps.
The run is consistent within itself (C weak throughout) and its labels are sound. Relative to B, C was about 3-5x weaker than in T089-T091 (C/B 0.32 vs 0.82-1.84), more than the imbalance accepted in T087, but unless the cause is dirt on the disc (a fault, as in T092) this is real placement-to-placement variation that a general model has to handle. T093 is therefore included as a normal placement in the leave-one-placement-out results, which are also reported without it.

## Decision & next
- Check the table under the frame at 270 deg (joint or seam, flatness) and the face of disc C.
- Add a 3-tap check (`check_pico.py --taps 3`) after setting the frame down, before each placement run, so a weak disc is caught before 10 minutes of tapping.

## Notes (user)
<!-- User's own section. Claude never edits anything here. -->
