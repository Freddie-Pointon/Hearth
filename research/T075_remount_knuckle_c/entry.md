---
id: T075
title: Mixed-force knuckle run on C13 - two runs from today generalise to a fresh run
date: 2026-12-07
config: C13
status: info
headline: Fresh run with light/medium/firm taps on the same mount: today's model (T071+T073) gets 72 % within ±30° (median 18°), yesterday's 33 %, both combined 67 % - adding the other mount's data did not help
---

## Aim
Add tap-force variation to the training data (light, medium and firm at every spot), and check how today's two-run model copes with a fresh run on the same mount before the setup is moved.

## Setup
C13, not moved since T071. Command: `py tap.py remount_knuckle_c --double --sweep 30 --taps 3 --dist 12 --tool knuckle --tags "side=10 chA=P2b chB=P4 chC=P3 paper=holes remount=1 force=mixed" --thr 40 --config C13`. Data: `C:\IoT\research\T075_remount_knuckle_c\`. T074 was the abandoned first attempt.

## Procedure
Knuckle double taps, 12 spots every 30° at 12 cm; at each spot one light, one medium and one firm double tap.

## Physical observations
None recorded beyond the force variation.

## Results
| Model → T075 | Within ±30° (double taps) | Median error |
|---|---|---|
| Today (T071+T073) | **72 %** | **18°** |
| Yesterday (T062+T063) | 33 % | 36° |
| Both combined | 67 % | 21° |

- 36 events, 32 double taps detected.
- Median peak A / B / C 255 / 710 / 142 mV; share 24 / 61 / 14 % (close to T073).
- Plane-wave timing: median 25°, right disc sector 25/31.

![Plane-wave angle per spot](angles.png)

## Analysis
Two runs from the same mount (33 % with one run → 72 % with two) cope with a fresh, force-varied run on that mount. Data from the other mount (6 Dec) did not help on this one (67 %). This is the "same mount, later" case only; the real question is a new mount (T076).

## Decision & next
Enough training data for the move test: today's model = T071+T073+T075, combined = + T062+T063. Next: turn the setup (T076).

## Notes (user)
<!-- User's own section. Claude never edits anything here. -->
