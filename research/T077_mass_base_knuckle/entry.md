---
id: T077
title: Baseline before the 500 g load test - per-leg loads, nothing touched since T076
date: 2026-12-07
config: C14
status: info
headline: Same mount as T076 three hours later, untouched, yet disc B's median tap peak rose 98 → 800 mV (5 events above 1.5 V, clipping) and B fired first almost everywhere; plane-wave median error 33°. The per-leg loads are not a stable reference.
---

## Aim
Baseline for the "is 500 g on a plate too much?" test (T079/T080). The user had found a 500 g mass for the CAD rig; the earlier ≤110 g per foot rule came from T045 (198 g on one disc), which was confounded by a remount and a possibly damaged disc. Plan set before the test: per-leg loads (this run) → plate + 500 g → back to the per-leg loads, with pass criteria fixed in advance (see T079).

## Setup
C14 as in T076 (rig not moved), per-leg loads as left after T076 (type and mass still not recorded). Command: `py tap.py mass_base_knuckle --double --sweep 30 --taps 3 --dist 12 --tool knuckle --tags "side=10 chA=P2b chB=P4 chC=P3 paper=holes rot=90 load=legs" --thr 40 --config C14`. Code files-c90289df53, cap-1.7a. Data: `C:\IoT\research\T077_mass_base_knuckle\`. Analysis: `C:\IoT\code\analysis\mass_checks.py`.

## Procedure
Knuckle double taps, 12 spots every 30° at 12 cm, 3 per spot (36 events).

## Physical observations
None recorded. Nothing knowingly touched since T076 (12:33).

## Results
| | T076 (12:33) | T077 (15:54) |
|---|---|---|
| Median tap-1 peak A / B / C | 158 / 98 / 128 mV | 151 / **800** / 90 mV |
| Largest B peak | 293 mV | **1658 mV** (5 events > 1.5 V) |
| Double taps detected | 35 / 36 | 27 / 36 |
| Ringing "died" within 450 ms | most spots | mostly not |
| Plane-wave, combined | median 28°, right sector 29/36 | median **33°**, 12/35 within ±20°, right sector 18/35 |

On the six spots used under the plate (90, 120, 150, 240, 270, 300°): real 2nd tap found 11/18; same-run model (tap 1, leave-one-out) 100 % within ±30° (7°); calibration with one double tap per spot 78 % (7°).

![Typical event per spot: B (black) dominates and rings](double_overview.png)

## Analysis
B (P4) fired first at nearly every spot, including 0–60° and 180–270° where A or C should lead, so the plane-wave angles collapsed into 60–150°. B is near the ±1.65 V input limit on firm taps, which distorts the first-bump and loudness features. Nothing was changed on purpose, so B's seating changed by itself within three hours (T076 had the opposite: B collapsed to 99 mV). This is the same seating drift as T071–T076, and P4 has shown 800–1650 mV before (5–6 Dec).
Consequence for the test design: a "back to the per-leg loads" return run could not be expected to match T077, so the control was changed to a remount of the plate itself (T080).

## Decision & next
Plate + 500 g next (T078/T079). Keep T077 as the record of how the per-leg loads behaved; compare the plate runs with it on the six reachable spots only.

## Notes (user)
<!-- User's own section. Claude never edits anything here. -->
