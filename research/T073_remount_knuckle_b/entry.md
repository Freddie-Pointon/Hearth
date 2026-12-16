---
id: T073
title: Second knuckle training run on C13 (lighter taps) - the mount drifts without moving
date: 2026-12-07
config: C13
status: info
headline: Same mount ~10 min after T071, nothing moved, lighter taps: a model trained on T071 gets only 33 % within ±30° (yesterday's 42 %); A's signal halved and the B/A loudness ratio moved 9× its normal spread. Trained on T071+T073 together: 81 % (leave-one-out)
---

## Aim
Second training run on the remounted setup (repeat of T071), so today's model has two runs like yesterday's (T062+T063). Gives a fresh-run check on the same mount.

## Setup
C13, unchanged since T071 (not moved). Command: `py tap.py remount_knuckle_b --double --sweep 30 --taps 3 --dist 12 --tool knuckle --tags "side=10 chA=P2b chB=P4 chC=P3 paper=holes remount=1" --thr 40 --config C13`. Data: `C:\IoT\research\T073_remount_knuckle_b\`. T072 was the abandoned first attempt.

## Procedure
As T071: knuckle double taps, 12 spots every 30° at 12 cm, 3 per spot.

## Physical observations
User tapped a lot lighter than in T071.

## Results
| Model → T073 | Within ±30° (double taps) | Median error |
|---|---|---|
| T071 only (same mount) | 33 % | 37° |
| Yesterday (T062+T063) | 42 % | 36° |
| T071+T073 pooled, leave-one-event-out | 81 % | 11° |

- 36 events, 33 double taps detected.
- Median peak A / B / C: T071 310 / 416 / 158 mV → T073 166 / 458 / 107 mV; share 37 / 44 / 19 % → 22 / 63 / 14 %.
- Feature shift T071 → T073 (in within-run spreads, same spot): log amp B/A **9.0**, C/A 1.0; onset lags 0.6–1.8.
- Noise floor unchanged (2.8 / 2.9 / 2.1 mV rms).

![Plane-wave angle per spot](angles.png)

## Analysis
With nothing moved, the disc responses still changed a lot between two runs ten minutes apart. A dropped by half while B rose slightly, so a uniform change in tap force does not explain it alone, though softer taps are known to favour P4 (T060–T065), so tap force can shift the ratios. Unstable seating (masses settling or rocking, cf. C's wobble in T071) is the other candidate. Either way the current mounting is not stable over minutes, which is the main argument for the rig.
Encouraging: trained on both T071 and T073, the model handles both states (81 %, optimistic as it is within one session).

## Decision & next
Add one more training run with deliberately mixed force (T075), then move the setup (T076).

## Notes (user)
<!-- User's own section. Claude never edits anything here. -->
