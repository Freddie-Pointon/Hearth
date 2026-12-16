---
id: T105
title: Surface sweep 1 - IKEA study desk, pen double taps at 25 cm, no calibration
date: 2026-12-15
config: C21
status: partial
headline: Plain TDOA works on the IKEA desk without retuning - median error 10.5 deg, 35/36 double taps within +/-30 deg, one over 45 deg (+47 at 120 deg); 32/36 double taps detected. The direction bias pattern differs from MDF, so the MDF per-angle correction makes the desk worse (median 13.5 deg) - calibration has to be per table
---

## Aim
First table of the surface sweep for the evaluation: does pen double-tap TDOA (onset v3, no calibration) find the right direction on a table other than the MDF plank it was developed on? Same protocol as T098/T099, on the user's IKEA study desk.
Working pass bar (proposed 15 Dec, as MDF met in T099): >= 90 % within +/-30 deg and none over 45 deg.

## Setup
C21, Hearth at the centre of the desk, rot 0. `placement.py --rot 0 --pos ikea_desk_centre --tools pen --dists far --min-gap 180 --sharp-gate 50 --config C21 --tags "surface=ikea_desk"`: 12 angles x soft, medium, hard = 36 double taps. Tagged dist=far, but the desk is small, so taps were at **about 25 cm** (T098/T099 far = 40-50 cm). Firmware cap-2.1, code files-3d10a64918 (as in info.md). Data: `C:\IoT\Research\T105_place_ikea_desk_centre_rot0\`.
Desk: IKEA, described by the user as MDF; construction (solid or honeycomb core), size, finish and what was on the desk not recorded yet.

## Procedure
36 double taps in sweep order, 39 events including 3 rejections.
**Relabel:** the third double tap of the 300 deg block (event 35) was actually tapped at 330 deg (user). It is scored at 330 deg below; the raw data and its tag are unchanged, so the automatic summary and angles.png still show it at 300 deg (+45 deg there).

## Physical observations
User: desk is small, so taps only about 25 cm from Hearth; third tap of 300 deg was on 330 deg.

## Results
| | Value |
|---|---|
| Double taps scored / median error | 36 / 10.5 deg (mean 11.5) |
| Within +/-20 / +/-30 deg / over 45 | 32 (89 %) / 35 (97 %) / 1 |
| Double taps detected (2nd tap found) | 32 / 36 (89 %) |
| Gate rejections | 3 extra events (14, 34, 37), 10-13 mV above 2 kHz - no real tap rejected |
| Tap 1 vs tap 2 disagreement | median 1 deg, max 39 (0 deg, event 1) |

Per-angle errors (combined estimate per double tap, deg):
| Angle | 0 | 30 | 60 | 90 | 120 | 150 | 180 | 210 | 240 | 270 | 300 | 330 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Errors | +21 -18 -20 | -9 0 0 | -5 -4 -2 | -17 -17 -15 | -21 +1 +47 | +14 +12 +7 | +22 +19 +18 | +16 -1 -2 | +18 +6 +5 | +16 +4 -8 | +7 -9 | +14 +1 -2 +15 |
| Median | -18 | 0 | -4 | -17 | +1 | +12 | +19 | -1 | +6 | +4 | -1 | +7.5 |
| T098 v3 (MDF, 40-50 cm) | -3 | -7 | -7 | -1 | +1 | +1 | -1 | -5 | +27 | +16 | +17 | -4 |

Does a per-angle correction carry over between tables? (rough checks from per-angle medians, not a proper calibration test)
| Correction applied to T105 | Median error | Within +/-30 | Over 45 |
|---|---|---|---|
| None | 10.5 deg | 35/36 | 1 |
| T098's MDF per-angle bias | 13.5 deg | 35/36 | 1 |
| Desk's own bias (leave-one-out per angle) | 8.5 deg | 33/36 | 1 |

![Estimated vs true angle (automatic plot; event 35 still shown at 300 deg)](angles.png)

## Analysis
Plain TDOA transferred to the desk without any retuning: 97 % of double taps landed within +/-30 deg, close to MDF far in T095-T099 (91 %), though at a shorter distance (25 vs 40-50 cm), so the two are not a like-for-like comparison. It just misses the proposed bar because of one double tap at +47 deg (120 deg, hard tap, event 16), where both taps agreed on 167 deg - a consistent misreading of that tap rather than noise in one tap; whether the tap was off its mark was not recorded.
The bias is systematic but has a different shape from MDF: on the desk it sits at 0 and 90 deg (-17 to -18) and 150-180 deg (+12 to +19), while the MDF bias at 240-300 deg (+16 to +27) is mostly absent. Applying MDF's correction therefore makes the desk worse, while the desk's own bias would help a little. This supports the plan to correct direction during per-table calibration (pairing), and shows the correction cannot be fixed at the factory from one table.
Detection: in the 4 missed double taps (events 8, 9, 11, 33) the 450 ms high-pass envelope shows no second tap at all, so the second tap came outside the window (slower than 400 ms, or the first tap was missed before arming); the detector did not miss a second tap that was there. The desk rings longer than MDF (ringing died after 89-219 ms vs about 52-118 ms in T099), still inside the 180 ms minimum gap in most events. Hard taps at 25 cm clipped on several events (peaks 1650-1717 mV); the clipped double taps did not have noticeably larger errors.
Limits: one desk, one placement, 3 double taps per angle, 25 cm only, desk construction not recorded, one person tapping.

## Decision & next
- Keep the desk result as surface 1 of the evaluation; record the desk's construction (model name / label) and size before the next table.
- Per-table calibration stays the plan; the held-out calibration test is still needed (T099).
- Next: next surface; finish the session with an MDF control sweep **at 25 cm** so the desk has a like-for-like reference.

## Notes (user)
<!-- User's own section. Claude never edits anything here. -->
