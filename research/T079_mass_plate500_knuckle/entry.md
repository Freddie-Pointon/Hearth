---
id: T079
title: Hollow chess board over the three legs + 500 g mass resting loose on it
date: 2026-12-07
config: C15
status: fail
headline: No clipping (B max 1246 mV) and direction cues intact (same-run model 89 % within ±30°, 3°), but the loose mass kept the stack wobbling for > 450 ms, so 19 of 28 "2nd taps" were false triggers at 100–150 ms and only 8/28 real 2nd taps were found.
---

## Aim
Is 500 g on a plate over the legs too much for the tap sensing (for the CAD rig)? Pass criteria set before the test (7 Dec): no channel above ~1.5 V; ≥ 34/36 double taps detected (≈ 28/30 for six spots); a first bump on all three discs; median peaks within ½–2× after reseating the plate; one calibration double tap per spot → ≥ 80 % within ±30°.

## Setup
C15 = C14 with the per-leg loads lifted off (legs held in their template holes) and a hollow chess board laid across the three legs, 500 g mass placed in the centre, not fixed (board mass not recorded). Only six spots are reachable round the board: 90, 120, 150, 240, 270, 300° at 12 cm, 5 double taps each. Command: `py tap.py mass_plate500_knuckle "angle=90 … load=plate500:5" … "angle=300 … load=plate500:5" --double --thr 40 --config C15` (tags as T077 plus load=plate500). Code files-c90289df53. Data: `C:\IoT\research\T079_mass_plate500_knuckle\`. Analysis: `C:\IoT\code\analysis\mass_checks.py`.

## Procedure
30 knuckle double taps (6 spots × 5). Events 16 and 17 (240°) excluded: triggered by the user's laptop.

## Physical observations
Two triggers at 240° came from the laptop. The board itself is "a bit wobbly in its own right" (user, after T080).

## Results
| (six spots) | T077 per-leg loads | **T079 board + 500 g, loose** |
|---|---|---|
| Real 2nd tap found (gap 150–400 ms) | 11 / 18 | **8 / 28** |
| False 2nd tap at 100–150 ms | 1 / 18 | **19 / 28** |
| Ringing died within 450 ms | 6 / 18 | 3 / 28 |
| Median tap-1 peak A / B / C | 171 / 907 / 99 mV | 222 / 558 / 160 mV |
| Max peak A / B / C; events > 1.5 V | 228 / 1632 / 125 mV; 3 | 515 / 1246 / 307 mV; **0** |
| Plane-wave (tap 1) | median error 85–133° on C's side | median **9°**, 13/20 within ±20°, sector 19/20 |
| Same-run model, tap 1, leave-one-out | 100 % (7°) | 89 % (3°) |
| Calibration, 1 double tap per spot | 78 % (7°) | 70 % (15°) |

![Typical event per spot: after each tap B's raw signal keeps swinging 100–200 mV in humps ~20 ms apart; the detector takes it as tap 2 at ~100 ms, while the real 2nd tap sits at 200–235 ms](double_overview.png)

## Analysis
The load itself looks healthy for tap 1: B no longer clips, A and C are 1.5–2× larger, and the untrained plane-wave estimate is far better than T077 on C's side (C/A now lead where they should). The failure is the tail: a slow, barely decaying wobble keeps B's fast-rise signal at ~40 mV, so the double-tap detector fires as soon as it may (100 ms) and misses the real 2nd tap. T080 (same setup, mass taped to the board) shows the wobble came mainly from the loose mass, not from the 500 g as such.
Limits: six spots on half the circle; the comparison baseline (T077) had B clipping; the board is hollow and wobbly; board mass unknown.

## Decision & next
Fail on double-tap detection only; repeat with the mass taped down (T080) to separate a loose mass from the mass itself.

## Notes (user)
<!-- User's own section. Claude never edits anything here. -->
