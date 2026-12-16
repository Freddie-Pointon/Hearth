---
id: T092
title: Placement data set 4/8 - centre, rot 270 (disc A fault - excluded from the main training set)
date: 2026-12-10
config: C18
status: fail
headline: Disc A's signal fell to about a quarter (tap 1 median A / B / C 119 / 199 / 161 mV vs 417-609 / 162-313 / 257-298 in T089-T091), with 8 missed 2nd taps and late, ms-long onsets on A. Tap checks showed A weak at 270 deg and again back at ~0 deg, so the fault was at the disc, not the table; wiping the underside of A's disc restored it (678 mV beside A). Placement 4 is repeated.
---

## Aim
Placement 4 of the data set: centre, frame and template at 270 deg.

## Setup
C18; `placement.py --rot 270 --pos centre --min-gap 180 --edge 0 30 150 180`. The `--edge` angles were Claude's prediction and were wrong: the user reports the far spots at 60, 90, 120, 240, 270 and 300 deg were the ones near the table edge (the `edge=1` tags in this run are on the wrong blocks). Data: `C:\IoT\research\T092_place_centre_rot270\`.

## Procedure
144 events in sweep order.

## Physical observations
User: edge spots as above. After the run, the underside of disc A was wiped ("maybe it had something stuck on it"), which fixed it.

## Results
| | T089 | T090 | T091 | **T092** |
|---|---|---|---|---|
| Tap 1 median A / B / C (mV) | 609 / 187 / 291 | 445 / 313 / 257 | 417 / 162 / 298 | **119 / 199 / 161** |
| Double taps | 142 | 142 | 142 | 136 |
| Tap 1 not quiet | 3 | 5 | 4 | 11 |
| Plane-wave median error | 26 deg | 25 deg | 26 deg | 33 deg |

Tap checks (`check_pico.py --taps 3`, own-disc peak A / B / C):
| When | A | B | C |
|---|---|---|---|
| At 270 deg, after T092 | 222 | 1012 | 515 |
| Turned back to ~0 deg | 114 | 595 | 456 |
| After wiping A's disc underside | **678** | 1120 | 335 |
Each disc was first to respond when tapped beside it in the last check.

## Analysis
A's weakness persisted when the frame was turned back, so it was not the table under A's foot at this orientation; something on the underside of disc A (between the disc and the table) cut its coupling, as with the tape residue found under a disc at 15:30. It happened between T091 and T092, while the frame was being turned. The relative sensitivity of the three discs also shifts each time they are handled (B weakest in T087, strongest in the last check), so contact on double-sided tape against the table is not stable between handlings. A fixed, protected contact face would be needed for a product; for the data set, per-placement level normalisation and a quick tap check between placements are the safeguards.

## Decision & next
- Exclude T092 from the main training set (keep it as an example of a degraded disc).
- Repeat placement 4 with the correct edge angles.
- Before each placement: wipe the three disc faces and the table area, then run the noise check.

## Notes (user)
<!-- User's own section. Claude never edits anything here. -->
