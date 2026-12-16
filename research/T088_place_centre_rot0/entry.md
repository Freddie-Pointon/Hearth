---
id: T088
title: Placement centre_r0, first attempt (random order) - stopped after 12 events
date: 2026-12-10
config: C18
status: void
headline: Stopped by the user after 12 events - the shuffled spot order was too hard to follow. Excluded from the placement data set (centre_r0 repeated as a sweep). Finding - at a 30 mV trigger with 100 ms minimum gap, 10/12 events took tap 1's ringing as the 2nd tap (gap 100-108 ms); placement.py now uses a 150 ms minimum gap.
---

## Aim
First placement of the orientation/position data set (frame at the table centre, rot 0), random block order, soft/medium/hard per block.

## Setup
C18; `placement.py --rot 0 --pos centre --strengths smh` (random order, 30 mV trigger, default 100 ms minimum gap). Data: `C:\IoT\research\T088_place_centre_rot0\`.

## Physical observations
User: the random angles were hard to follow; switched to sweeping round the circle.

## Results
12 events (120 deg near knuckle x3, 30 deg near knuckle x3, 30 deg far finger x3, 90 deg far knuckle x3). Gap to the "2nd tap": 100.0-108.0 ms in 10/12 events, with tap 2 flagged not quiet; only events 7 and 9 had real 2nd taps (233, 210 ms).

## Analysis
At 30 mV the ringing after tap 1 is still above the trigger at the earliest allowed 2nd-tap time (100 ms), so the detector fires on it and the real 2nd tap (~200-250 ms) is lost. Tap 1 data is unaffected, but the run is incomplete and in a different block order from the rest of the set.

## Decision & next
- Void for the data set; repeat centre_r0 as a sweep.
- `placement.py` now sweeps the circle (knuckle near, finger near, knuckle far, finger far at each angle) and passes `--min-gap 150` to tap.py. Watch the first blocks: if 2nd-tap gaps sit at exactly ~150 ms, the ringing still outlasts the gap.
- For the product: a 2nd-tap rule that ignores triggers much weaker than tap 1 (suggested after T080) would fix this properly.

## Notes (user)
<!-- User's own section. Claude never edits anything here. -->
