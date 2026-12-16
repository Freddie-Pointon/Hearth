---
id: T080
title: Same board + 500 g, mass taped to the board - is the wobble a loose mass or the load?
date: 2026-12-07
config: C15
status: partial
headline: Taping the mass fixed double-tap detection (real 2nd tap 27/30, ringing dies at ~150 ms) with no clipping, and a model trained on T079 still scores 87 % here - 500 g fixed rigidly is not too much. Missed: one-tap-per-spot calibration 70 % (criterion 80 %; per-leg baseline 78 %).
---

## Aim
After T079: is the long wobble caused by the mass moving on the board, or by the mass on the feet? Also serves as the reseat check (the board stack was disturbed to tape the mass) and tests whether a 2nd tap landing during the wobble is still readable.

## Setup
C15 with the 500 g mass taped to the hollow chess board (board still loose on the leg tops; board mass not recorded). Same six spots at 12 cm, 5 double taps each. Command: `py tap.py mass_plate500_taped_knuckle "angle=90 … load=board500 fixed=mass:5" … --double --thr 40 --config C15`. Code files-c90289df53. Data: `C:\IoT\research\T080_mass_plate500_taped_knuckle\`. Analysis: `C:\IoT\code\analysis\mass_checks.py`.

## Procedure
30 knuckle double taps (6 spots × 5); spot positions approximate (hard to reach under the board).

## Physical observations
The chess board is hollow and "a bit wobbly in its own right"; the user thinks it contributes to the remaining ringing.

## Results
Pre-set criteria:
| Criterion | Result | |
|---|---|---|
| No channel above ~1.5 V | max A / B / C 447 / 859 / 377 mV | pass |
| Double taps detected (≈ 28/30) | real 2nd tap 27/30; 2 false at 100–150 ms, 1 missed | just below |
| Peaks within ½–2× after disturbing the stack (T079 → T080) | median A / B / C 222 → 170, 558 → 482, 160 → 184 mV | pass |
| Calibration, 1 double tap per spot → ≥ 80 % within ±30° | 70 % (16°), mean of 5 | fail (T077: 78 %, T079: 70 %) |

Other results:
| | T079 (loose) | T080 (taped) |
|---|---|---|
| Ringing died within 450 ms | 3 / 28 | 20 / 30 (median 154 ms; T077: 208 ms) |
| Same-run model, tap 1, leave-one-out | 89 % (3°) | 93 % (5°) |
| Model from the other run, tap 1 | T080 → T079: 82 % (7°) | T079 → T080: **87 % (12°)** |
| Model from T077 (per-leg loads), tap 1 | 50 % (46°) | 43 % (67°) |
| Plane-wave, combined | median 9° | median **46°**, 7/23 within ±20°, sector 17/23 |
| Real 2nd tap vs tap 1 of the same event (model trained on the other events' tap 1, n = 27) | – | tap 1 96 % (6°), tap 2 89 % (10°) |

![Typical event per spot with the mass taped down](double_overview.png)

## Analysis
The false triggers in T079 came from the loose mass: taped down, the stack rings for about as long as the per-leg loads did and the detector finds the real 2nd tap almost every time. With the mass fixed, nothing points to 500 g being too much: no clipping, healthy levels on all three discs, a learned model that works within the run (93 %) and transfers between T079 and T080 (82–87 %), and a 2nd tap that is only slightly harder to read than the 1st despite the remaining ringing.
The untrained plane-wave estimate swung from 9° to 46° between T079 and T080 while the learned model transferred, so plane-wave timing is the more fragile cue under this load; the change from per-leg loads to the board is a new mount (43–50 %), as expected from T071–T076.
The calibration criterion was missed, but with six spots 60° apart and only six training taps it was too strict: the per-leg baseline also scored only 78 %.
Limits: one table, half the circle, approximate spots, hollow wobbly board of unknown mass resting loose on the legs, one session; a printed frame will couple differently.

## Decision & next
- 500 g on a plate is acceptable for the rig **if everything is fixed rigidly**: bolt the mass through the centre, solid (non-hollow) plate, screwed/bonded load path, no loose parts.
- User: CAD the frame next.
- First run on the printed frame: repeat this six-spot knuckle test; accept if ringing dies within ~200 ms, ≥ 28/30 real 2nd taps, no channel above 1.5 V. Record the total mass in the new config.
- Optional firmware safeguard: ignore a 2nd trigger much weaker than tap 1 (false ones here were ~10 % of tap 1).

## Notes (user)
<!-- User's own section. Claude never edits anything here. -->
