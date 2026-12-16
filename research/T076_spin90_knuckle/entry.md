---
id: T076
title: Setup turned 90° on the table - models from earlier mounts vs a short calibration
date: 2026-12-07
config: C14
status: fail
headline: After turning the setup (and template) 90°, yesterday's, today's and combined models all score 44–47 % within ±30° (no better than plain timing, median 28°) - below the 50 % "calibration needed" mark; one calibration double tap at each of 12 spots recovers ~85 %. Loudness features break across mounts, timing features carry over
---

## Aim
Does training on more than one mount help on a new, unseen mount? Pass criteria set before the test (7 Dec): more mounts help if the combined model reaches ≥ 70 % within ±30° and clearly beats both single-mount models; calibration needed if all three stay below 50 %.

## Setup
C14 = C13 with the setup and the paper template turned together by 90° on the same table (rotation direction not recorded), legs in the template holes; angles therefore stay relative to the setup (0° = A). Masses pressed down. Command: `py tap.py spin90_knuckle --double --sweep 30 --taps 3 --dist 12 --tool knuckle --tags "side=10 chA=P2b chB=P4 chC=P3 paper=holes rot=90" --thr 40 --config C14`. Data: `C:\IoT\research\T076_spin90_knuckle\`. Analysis: `C:\IoT\code\analysis\mount_checks.py`.

## Procedure
Knuckle double taps at natural force, 12 spots every 30° at 12 cm, 3 per spot.

## Physical observations
User tends to tap lighter around A, because the breadboard is there and they are careful not to hit the electronics (applies to the other runs too).

## Results
| Model → T076 | Within ±30° (double taps) | Median error |
|---|---|---|
| Today (T071+T073+T075) | 44 % | 45° |
| Yesterday (T062+T063) | 47 % | 34° |
| Combined (all five) | 47 % | 31° |
| Timing features only (all five runs) | 50 % | 31° |
| Loudness features only (all five runs) | 3 % | 87° |
| Plane-wave timing, no model | right disc sector 29/36 | 28° |
| Trained on T076 itself (leave-one-out) | 97 % | 15° |

Calibration simulation on T076 (calibrate with one double tap per spot, test on the remaining double taps; mean of 3 repeats):
| Calibration spots | Calibration taps only | + all older runs |
|---|---|---|
| 12 (every 30°) | 88 % (16°) | 82 % (15°) |
| 6 | 64 % (22°) | 71 % (18°) |
| 4 | 51 % (29°) | 59 % (24°) |
| 3 | 54 % (27°) | 66 % (24°) |

Feature shift, earlier runs → T076, in within-run spreads (same spot): log amp B/A **20.4**, C/A 3.3, 20 %-crossing lags 2.0–3.7, AIC / first-peak lags 0.3–0.9.

Disc diagnostics per run (median): noise 2.7 / 2.7 / 2.4 mV rms (unchanged in all runs); peak A / B / C **159 / 99 / 125 mV** (B was 400–935 mV in every earlier run); share 41 / 26 / 32 %.

![Left: earlier-mount models on T076 against the 70 % pass mark. Right: simulated calibration with 3–12 spots](mount_checks.png)

## Analysis
"Calibration needed" by the pre-set criteria: no model trained on earlier mounts works here, and the combined model is no better than the single ones. The learned models then do no better than plane-wave timing, which needs no training.
Why: within a run, the loudness ratios are the model's most precise clue (B/A spread only 0.07 in log units), but they are set by how each disc couples to the table and they move 9–20× that spread between mounts. Trained on earlier runs, loudness alone scores 3 % here. The onset-timing features hardly move between mounts (≤ 1 spread), but they are noisy for soft taps, so on their own they reach only ~50 %. A per-run loudness offset correction (no labels) lifted loudness-only to 39 % but not the full model (39 %), so the direction pattern of loudness changes, not just its level.
Cause of the changes: the noise floor is unchanged in every run (no wiring fault), and the discs change independently of one another, also without moving (T071 → T073), so disc seating/contact is the most likely cause; table position may add to it (B's 5× drop here could be seating or the new spot). C's resting level has been 25–50 mV low since this morning (small leak on channel C? check with a meter).
A short calibration works: 12 calibration double taps (~1 minute) give ~85 %; older data only helps when the calibration is very short. Limits: calibration and test come from the same session (T071 → T073 shows the current mount can drift within minutes); one table; one person; B's collapse confounds the rotation; tap force correlates with direction (lighter near A).

## Decision & next
- The current breadboard setup has too many uncertainties to train a general model (user, 7 Dec). Next: CAD the rig, so every disc is seated the same way (fixed, guided load; disc bonded to a rigid flat foot; leads clamped to the rig).
- Product direction: a short per-placement calibration (~12 taps, guided by the app) is the realistic route; test whether a general model can replace it with a leave-one-mount-out learning curve (about 6 mounts on 2–3 tables) once the rig exists.
- Rig data: vary force at every spot; keep the breadboard and cables out of the tapping circle.
- Decide P4 vs P6 in the rig with the centre-tap acceptance test.

## Notes (user)
<!-- User's own section. Claude never edits anything here. -->
