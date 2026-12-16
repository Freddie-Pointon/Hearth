---
id: T090
title: Placement data set 2/8 - centre of the table, rot 90
date: 2026-12-10
config: C18
status: info
headline: Clean run - 142/144 double taps, all gaps 201-290 ms (no false 2nd taps with the 180 ms window). First cross-placement test, training on one placement only - 38 % within +/-30 deg raw, 46 % with per-placement normalisation, 54 % with normalisation + symmetry augmentation (mean of T089 <-> T090).
---

## Aim
Placement 2 of the data set: frame and template turned 90 deg anticlockwise from placement 1, same centre position.

## Setup
C18; `placement.py --rot 90 --pos centre --min-gap 180` (sweep, 30 mV trigger, 2nd tap 180-400 ms). Data: `C:\IoT\research\T090_place_centre_rot90\`.

## Procedure
144 events in sweep order (knuckle near, finger near, knuckle far, finger far; soft, medium, hard).

## Physical observations
Not yet reported (which far spots needed tapping near the table edge).

## Results
| | Value |
|---|---|
| Events / double taps | 144 / 142 |
| 2nd-tap gaps | 201-290 ms, none at the window limit |
| Plane-wave, untrained | median 25 deg, right sector 116/143 |

Cross-placement, learned model (`py -m analysis.placement_model T089 T090`), per double tap within +/-30 deg:
| Variant | T090 -> T089 | T089 -> T090 | Mean |
|---|---|---|---|
| Raw features | 48 % (32 deg) | 28 % (48 deg) | 38 % |
| + per-placement normalisation | 47 % (32 deg) | 45 % (32 deg) | 46 % |
| + symmetry augmentation (x6) | 52 % (29 deg) | 56 % (23 deg) | **54 %** |

## Analysis
The 180 ms window removed the false 2nd taps seen in T089. With only one placement to learn from, a model transfers poorly to a new orientation (38 %), matching T084 (20-53 %). Both planned fixes help: normalisation (+8 points) and symmetry augmentation (+8 more), so the model is learning more general relationships, not just one placement's quirks. This is a single pair of placements, so the numbers are noisy; the learning curve over all eight will show whether more placements close the gap to the ~94 % reached within a placement.

## Decision & next
- Continue: placement 3 = centre, rot 180.
- Analysis script saved as `C:\IoT\code\analysis\placement_model.py`.

## Notes (user)
<!-- User's own section. Claude never edits anything here. -->
