---
id: T087
title: Balance check after the tape fix (C18) - six-spot knuckle double taps
date: 2026-12-10
config: C18
status: partial
headline: Corner mapping confirmed (each channel first at its own corner) and imbalance down from 15x (T085) to 2.7x - tap 1 medians A / B / C 466 / 172 / 267 mV, max 1012 mV. Still above the 2x target, with F3 (channel B) weakest as in T082. 25/30 second taps detected at 40 mV.
---

## Aim
After C's output jumper was corrected and tape residue was removed from under a disc: are the three channels balanced (within 2x), below clipping, and is each channel's disc under its own corner, before starting the placement data set?

## Setup
C18: F1 on A, F3 on B (amp D), F2 on C; frame at the centre of the cleared table; 500 g taped. Command as T085 with `chB=F3 chC=F2 --config C18`, trigger 40 mV. Data: `C:\IoT\research\T087_balance_c18\`. (T086 was an aborted start of the same command.)

## Procedure
Medium knuckle double taps, 5 at each of 0, 60, 120, 180, 240, 300 deg, 12 cm.

## Physical observations
None reported.

## Results
| | A (F1) | B (F3) | C (F2) |
|---|---|---|---|
| Tap 1 median peak (mV) | 466 | **172** | 267 |
| Max peak (mV) | 1012 | 517 | 534 |
| T085 (C floating / tape) | 263 | 933 (F2) | 63 (F3) |
| T082 (same discs, other foot/channel) | 402 (F1) | 243 (F3) | 444 (F2) |

Per spot (tap 1 medians A / B / C): 0: 489 / 112 / 298; 60: 663 / 287 / 294; 120: 445 / 283 / 240; 180: 459 / 188 / 309; 240: 436 / 110 / 223; 300: 469 / 95 / 233.

First arrival: 0 deg A 5/5; 120 deg B 3/3; 240 deg C 3/3 (tap 1), so each channel's disc sits under its own corner.

Second taps found 25/30 (missed: 2 at 0, 2 at 120, 1 at 240); 5 first taps marked not quiet (table still ringing). Plane-wave: median 21 deg, right sector 20/30.

## Analysis
The large faults are gone: C is connected and the tape is off, so the spread fell from 15x to 2.7x, and arrival order confirms the channel-to-corner mapping. The remaining spread is A strong (even at C's own spot, 240 deg) and F3 weak; F3 was also the weakest disc in T082 (243 vs 402-444 mV), so this looks like a steady difference in disc or foot sensitivity rather than a fault. A fixed sensitivity difference can be normalised per channel; what matters for the data set is that it stays stable between placements. The missed second taps at 40 mV suggest medium second taps sit close to the trigger on this mount; the placement runs use 30 mV.

## Decision & next
- Accept for the placement data set, with per-channel amplitude normalisation in the analysis and a stop rule: run the noise check before each placement, and stop if any channel's median ratio moves outside ~4x or B's noise returns.
- Track per-channel tap medians per placement as a stability check.

## Notes (user)
<!-- User's own section. Claude never edits anything here. -->
