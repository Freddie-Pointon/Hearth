---
id: T091
title: Placement data set 3/8 - centre of the table, rot 180
date: 2026-12-10
config: C18
status: info
headline: 142/144 double taps, gaps 221-341 ms. Two taps in the wrong spot (events 133-134, tagged 330 knuckle near, were finger far at 300) - corrected in the analysis. Leave-one-placement-out over T089-T091 (2 placements to learn from) - 50 % raw, 43 % normalised, 52 % normalised + augmented; little change from one training placement (38 / 46 / 54 %).
---

## Aim
Placement 3 of the data set: frame and template at 180 deg from placement 1, same centre position.

## Setup
C18; `placement.py --rot 180 --pos centre --min-gap 180`. Data: `C:\IoT\research\T091_place_centre_rot180\`.

## Procedure
144 events in sweep order.

## Physical observations
User: the first two double taps of the 330 deg block (knuckle near) were accidentally finger taps at the far 300 deg spot. Events 133 and 134 are relabelled to 300 deg in `analysis/placement_model.py` (CORRECTIONS); the raw tags are unchanged. In T090 about four far spots needed tapping near the table edge (angles not recorded; from the table layout most likely 330, 0, 180, 210). From placement 4 on, `placement.py --edge` tags them.

## Results
| | Value |
|---|---|
| Events / double taps | 144 / 142 |
| 2nd-tap gaps | 221-341 ms |
| Tap 1 median peak A / B / C | 417 / 162 / 298 mV (T089 609 / 187 / 291) |
| Plane-wave, untrained | median 26 deg, right sector 102/141 |

Leave-one-placement-out (`py -m analysis.placement_model T089 T090 T091`), per double tap within +/-30 deg:
| Test placement | Raw | Normalised | Normalised + augmented |
|---|---|---|---|
| T089 (rot 0) | 53 % | 49 % | 50 % |
| T090 (rot 90) | 42 % | 38 % | 50 % |
| T091 (rot 180) | 53 % | 42 % | 56 % |
| **Mean (2 training placements)** | **50 %** | 43 % | **52 %** |
| Mean with 1 training placement (T090) | 38 % | 46 % | 54 % |

## Analysis
Raw features improve with a second training placement (38 -> 50 %), but the normalised + augmented variant stays at ~52 %, and normalisation alone now hurts. Within a single placement the same features reach 94 % (with examples of each tap type) or 65 % (tap type unseen, T089), so the shortfall comes from features that change with placement and tap type, not only from too little data. Three placements, mixed tools, distances and strengths; the curve is still noisy.

## Decision & next
- Continue to placement 4 (centre, rot 270), then re-check at the halfway point. If leave-one-placement-out is still ~50 % with three training placements, the data say per-placement calibration (98-100 %, T083-T084) is the practical route for the demo, and the general model becomes a documented limitation with this learning curve.

## Notes (user)
<!-- User's own section. Claude never edits anything here. -->
