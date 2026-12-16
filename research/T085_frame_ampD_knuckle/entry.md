---
id: T085
title: Channel balance check after moving channel B to op-amp D - six-spot knuckle double taps
date: 2026-12-10
config: C17
status: fail
headline: Channels badly unbalanced - tap 1 medians A / B / C 263 / 933 / 63 mV (15x, criterion 2x), and B clips (max 1640 mV). Detection 30/30 and the same-run model (93-100 %) still work. C at ~1/5 of its T082 level points to channel C having lost its x5.7 gain; fix before the placement data set.
---

## Aim
Before the placement data set: check that channel B, now built on op-amp D, has the same sensitivity as A and C (user suspected B was more sensitive). Repeat of the T082 test with the C17 wiring.

## Setup
C17: F1 on A, F2 on B (amp D), F3 on C; frame at the centre of the cleared dining table (placement-1 position, not the T082 spot); 500 g taped. Command as T082 with `chB=F2 chC=F3 --config C17`. Data: `C:\IoT\research\T085_frame_ampD_knuckle\`.

## Procedure
Knuckle double taps, 5 at each of 0, 60, 120, 180, 240, 300 deg, 12 cm. 30 events, none flagged.

## Physical observations
None reported.

## Results
| | A (F1) | B (F2, amp D) | C (F3) |
|---|---|---|---|
| Tap 1 median peak (mV) | 263 | **933** | **63** |
| Max peak (mV) | 463 | **1640** (above 1.5 V) | 137 |
| Same disc in T082 | F1 on A: 402 | F2 was on C: 444 | F3 was on B: 243 |
| Change vs same disc in T082 | x0.65 | x2.1 | **x0.26** |

Per spot (tap 1 medians A / B / C, mV): 0: 309 / 824 / 45; 60: 308 / 901 / 86; 120: 269 / 675 / 39; 180: 222 / 1134 / 63; 240: 222 / 1120 / 79; 300: 429 / 1494 / 98. C is weakest even at 240 deg, its own direction.

| | T082 | T085 |
|---|---|---|
| Real 2nd taps | 30/30 | 30/30 (one gap 103 ms) |
| Ringing died, median | 166 ms | 133 ms |
| Same-run model, leave-one-event-out | 100 % (2 deg) | 93 % per double tap (3 deg), 97 % per tap |
| Plane-wave, untrained | median 18 deg | median 44 deg, 4/28 within +/-20 |

## Analysis
Criteria failed on balance (15x vs 2x) and clipping (B above 1.5 V). Channel C reads about 1/4-1/5 of what disc F3 gave on channel B in T082, at every spot including its own direction, which matches the x5.7 gain stage being lost (C at unity gain would read 243 / 5.7 = ~43 mV). Channel C's parts (pins 8-10) sit next to the rows rebuilt for amp D (pins 12-14), so a gain-leg part may have been knocked. B at x2.1 may be partly the new placement (A also changed, x0.65) and partly disc F2 in the B foot; one run cannot separate disc, foot and amplifier.
The learned model still separates the spots within the run, but with C near 60 mV, soft and far finger taps would sit close to the noise on C, so the placement data set would be weak on one channel.

## Decision & next
- Check channel C's gain parts (47 kOhm pin 8 -> 9; 10 kOhm + 100 nF pin 9 -> GND) and amp D's parts by colour band before any more data.
- Then `check_pico.py --taps 3` peaks; if still unbalanced, swap the B and C disc leads at the board to see whether the low level follows the channel or the disc.
- Repeat this test; accept at medians within 2x and no channel above 1.5 V before starting placements.

## Notes (user)
<!-- User's own section. Claude never edits anything here. -->
