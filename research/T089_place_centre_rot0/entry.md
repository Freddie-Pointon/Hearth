---
id: T089
title: Placement data set 1/8 - centre of the table, rot 0 (sweep, knuckle/finger x near/far x soft/medium/hard)
date: 2026-12-10
config: C18
status: info
headline: 144/144 events, 142 double taps; 19 false 2nd taps at the 150 ms limit (fixed with --min-gap 180 from placement 2). Balance A / B / C 609 / 187 / 291 mV (3.3x, similar to T087). Within this placement a model scores 94 % within +/-30 deg when it has seen other taps of the same tap type, but only 65 % when the whole tap type (tool + distance + strength block) is held out.
---

## Aim
First placement of the orientation/position data set: frame at the centre of the cleared dining table, template at 0 deg. Every 30 deg: knuckle near (12 cm), finger near, knuckle far (~20-30 cm), finger far; each block soft, medium, hard.

## Setup
C18 (F1 on A, F3 on B via amp D, F2 on C; 500 g taped). `placement.py --rot 0 --pos centre` (sweep from 0 deg, 30 mV trigger, 2nd tap 150-400 ms). Data: `C:\IoT\research\T089_place_centre_rot0\`.

## Procedure
48 blocks x 3 double taps = 144 events, in sweep order. Tags include `place=centre_r0 order=sweep`.

## Physical observations
User: for the far taps at 60, 90, 270 and 300 deg the far spot was off the table top, so those were tapped on the edge of the table. (From placement 2 on: tap on the top surface ~2 cm from the edge instead, and report the angles.)

## Results
| | Value |
|---|---|
| Events / double taps | 144 / 142 |
| 2nd tap at the 150 ms limit (ringing) | 19 (gap median 244 ms otherwise) |
| Tap 1 quality ok | 141/144 |
| Tap 1 median peak A / B / C | 609 / 187 / 291 mV (T087: 466 / 172 / 267) |
| Tap 1 above 1.5 V | 1/144 |

Median tap 1 peaks hardly change with the strength label (e.g. finger near s / m / h on A: 648 / 633 / 778 mV), so the three strengths were close in practice.

Direction, learned model (features and random forest as `tap_model`), tap 1 plus real 2nd taps (gap >= 180 ms), per double tap within +/-30 deg:
| Test | Score | Median error |
|---|---|---|
| Leave one event out (other taps of the same block stay in training) | **94 %** | 10.5 deg |
| Knuckle near only, leave one event out | 94 % | 8.1 deg |
| Leave one block out (that angle's tool + distance + strength set unseen) | **65 %** | 23 deg |
| - knuckle / finger | 64 / 65 % | |
| - near / far | 71 / 58 % | |
| - soft / medium / hard | 60 / 71 / 63 % | |
| - far edge taps (60, 90, 270, 300) | 71 % | 19 deg |
| - worst angles | 150: 17 %, 60 / 180: 42 %, 30: 50 % | |

Untrained plane-wave: median 26 deg, right sector 96/131; large errors on the far side from A (150-210 deg), where A often arrives first.

## Analysis
Data collection worked: every block complete, almost all first taps clean, balance stable since T087. The only fault was the 2nd-tap window: at 30 mV the frame's ringing still crossed the trigger at 150 ms in 13 % of events, mostly far finger taps; those 2nd taps are excluded from training and the window moves to 180 ms.
The model result matters for the plan. With examples of the same tap type it is accurate (94 %), but it does not yet transfer to an unseen tool/distance combination at the same angle (65 %). The features that point to a direction depend on how and where the tap is made, so the general model will need every tap type in every placement - which the protocol provides - and the leave-one-placement-out score may be well below the within-placement figure. Disc A's large slow bump and A arriving first on the far side are consistent quirks of this mount that the model can learn, but they will not carry to a different mount.
Limits: one placement; edge taps at four far spots; strength labels weakly separated.

## Decision & next
- Keep collecting: placement 2 = centre, rot 90, with `--min-gap 180`; far spots that leave the table are tapped on the top surface near the edge, angles reported.
- In the analysis: use tap 1 always, tap 2 only with gap >= 180 ms; report leave-one-placement-out alongside these within-placement figures.

## Notes (user)
<!-- User's own section. Claude never edits anything here. -->
