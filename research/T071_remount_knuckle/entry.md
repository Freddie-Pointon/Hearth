---
id: T071
title: Remount check - yesterday's knuckle model after the setup was moved and put back
date: 2026-12-07
config: C13
status: fail
headline: Moved and put back, yesterday's model (T062+T063+T065) gets 31 % of double taps within ±30° (median 52°) vs 100 % before; a model trained on T071 itself gets 94 % (leave-one-out), so the information is there but the disc signals changed (B 931 → 416 mV, C 337 → 158 mV)
---

## Aim
Does the learned knuckle model survive the setup being moved and put back? This also gives a scored 12 cm baseline at marked spots (T069/T070 were judged by eye at free spots), and a disc-balance "before" with P4 still in place.
Pass criteria set before the test (7 Dec): robust if ≥ 90 % of double taps within ±30° and median ≤ 15°; fragile if < 70 %; in between = partial.

## Setup
C13 = C12 moved since 6 Dec and put back roughly where it was on the same dining table; legs in the template holes; LED ring connected but dark (tap.py does not drive it). Discs A = P2b, B = P4, C = P3. Firmware cap-1.7a, code files-78655f14f6.
Command: `py tap.py remount_knuckle --double --sweep 30 --taps 3 --dist 12 --tool knuckle --tags "side=10 chA=P2b chB=P4 chC=P3 paper=holes remount=1" --thr 40 --config C13`. Data: `C:\IoT\research\T071_remount_knuckle\`.
Scored offline with `analysis/tap_model.py` (train T062 T063 T065, skip T062:1-3); numbers reproduced by `analysis/mount_checks.py`.

## Procedure
Knuckle double taps, 12 spots every 30° at 12 cm, 3 per spot (36 events); paper template, spots tapped in order.

## Physical observations
Disc C sits closer to the centre of the table, and its mass wobbled a little.

## Results
| | Within ±30° (double taps) | Median error |
|---|---|---|
| Yesterday's model, before moving (T063/T065, 6 Dec) | 100 % | ~10° |
| **Yesterday's model on T071** | **31 % (11/36)** | **52°** |
| Model trained on T071 itself (leave-one-event-out) | 94 % | 11° |
| Plane-wave timing, no model | right disc sector 29/35 | 37° |

- 36 events, 29 double taps detected; Pico lag ≤ 11 ms.
- Errors are scrambled, not a constant rotation (per-spot median estimate: 0→348, 90→14, 120→212, 300→354 …).
- Median peak A / B / C: T063 239 / 931 / 337 mV → T071 310 / 416 / 158 mV. Share of the tap peak A / B / C: 18 / 59 / 22 % → 37 / 44 / 19 %.
- Noise floor unchanged (3.0 / 2.7 / 2.1 mV rms vs 2.7 / 2.6 / 2.1). C's resting level 1616 mV (1665 mV on 6 Dec).
- First disc to trigger: A was first at 0°, 30°, 60° and 300° (6 Dec, knuckle: A almost never first). B no longer dominates.

![Plane-wave angle per spot](angles.png)

## Analysis
Fragile by the pre-set criteria. The direction information is still in the signals (94 % when trained on this mount), but moving the setup changed the per-disc amplitudes unevenly (B −55 %, C −53 %, A +30 %), which a change of tap force cannot do. The model's top features are the loudness ratios, so the mapping it learned no longer applies. The unchanged noise floor argues against a wiring fault; disc seating (C's visible wobble) is the most likely cause. C's ~50 mV lower resting level suggests a small leak on channel C (worth a meter check) but cannot explain amplitude changes of this size.
P4's dominance on soft taps (T060–T065) largely disappeared after the move, so it was at least partly a mounting effect, not only the disc.
Limits: one remount; leave-one-out within one run is optimistic.

## Decision & next
The learned model is mount-specific. Hold off swapping P4 for P6 until the discs are in the rig (centre-tap acceptance test). Next: a second training run on this mount (T073), then move the setup again to test whether training on several mounts helps (T076).

## Notes (user)
<!-- User's own section. Claude never edits anything here. -->
