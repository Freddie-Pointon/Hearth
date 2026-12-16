---
id: T098
title: Confirmation run for onset v3 (15 % shared threshold) - pen double taps on the MDF plank
date: 2026-12-12
config: C19
status: pass
headline: On a run not used for tuning, onset v3 gives far taps (40-50 cm) a median error of 5 deg with 37/37 double taps within +/-30 deg (v2: 19 deg, 24/37, 10 over 45 deg). Near taps 12 deg, 32/35 within +/-30 deg (v2: 9 deg, 34/35). Sharpness gate: 10 footsteps rejected, no real tap lost. v3 adopted in analysis/common.py.
---

## Aim
Confirm on fresh data that the shared 15 % onset threshold (chosen on T095/T096) removes the far-tap failures without spoiling near taps, before making it the default picker.

## Setup
C19 as T096. `placement.py --rot 0 --pos mdf_centre --tools pen --config C19 --min-gap 180 --sharp-gate 50 --tags "surface=mdf"`. Code files-29be1f98db, firmware cap-1.7a (the run summary and live angles used v2; v3 applied to the same raw captures afterwards). Data: `C:\IoT\research\T098_place_mdf_centre_rot0\`.

## Procedure
72 double taps in sweep order (82 events including rejections). Far spots at 40-50 cm. Event 79 was tagged as a 330 deg near tap but tapped at the far 330 deg spot; retagged `dist=far` in `events.csv` (note added), so block 23 has two near and block 24 four far double taps.

## Physical observations
User: the last near tap at 330 deg was actually done at the far spot (event 79).

## Results
Gate: 10 events rejected (19, 20, 21, 43, 47, 48, 55, 62, 63, 78), all with 10-13 mV above 2 kHz. Real taps with no 2nd tap found: events 2, 17, 18, 77. Largest tap-1 peak 1745 mV.

Plane-wave angle per double tap, same raw captures scored with both pickers:
| | Near (12 cm), 35 double taps | Far (40-50 cm), 37 double taps |
|---|---|---|
| v2 fixed threshold: median / within +/-20 / +/-30 / over 45 | 9 deg / 31 (89 %) / 34 (97 %) / 1 | 19 deg / 19 (51 %) / 24 (65 %) / **10** |
| **v3 15 % shared threshold** | 12 deg / 26 (74 %) / 32 (91 %) / 1 | **5 deg / 34 (92 %) / 37 (100 %) / 0** |

All three MDF runs, per double tap (T095 misfires excluded):
| | Near: median / within +/-30 / over 45 | Far: median / within +/-30 / over 45 |
|---|---|---|
| v2 | 10 deg / 95 % / 1 of 102 | 22 deg / 57 % / 30 of 105 |
| v3 | 13 deg / 91 % / 3 of 102 | 8 deg / 91 % / 0 of 105 |

![Angle error per double tap against the true angle, v2 (grey, open) and v3 (pink, filled), near and far.](v2_v3_angles.png)

## Analysis
The 15 % shared threshold holds up on data it was not tuned on: every far double tap is within +/-30 deg and the median far error drops from 19 to 5 deg, consistent with the ripple explanation in T096. T098 far is better than T095/T096 far under v3 (85-89 % within +/-30 deg), possibly because the far taps were more consistent in this run; three runs are not enough to say.
Near taps pay a small price (median 9 -> 12 deg, within +/-20 deg 89 -> 74 %), as in T096. One near double tap (330 deg) is off by ~70 deg under v3. If near accuracy matters later, the remaining near error looks partly like fixed per-disc offsets (repeated biases at 0, 30 and 180 deg across runs), which a short calibration could remove.
With pen taps on this table, plain plane-wave TDOA (no training) now places 91-100 % of double taps within +/-30 deg from 12 cm out to 40-50 cm, enough for the LED direction and the demo.
Limits: one surface, one puck position and orientation, one person tapping; far distance estimated, not marked; tap strengths not separated.

## Decision & next
- Onset v3 adopted: `analysis/common.py` now picks onsets with the shared threshold max(v2 threshold, 0.15 x the tap's largest high-passed peak from 0.5 ms before to 1.5 ms after the earliest v2 onset). v2 onsets are kept as `onset_v2_us_*` and `ONSET_REL = 0` restores v2 exactly (checked: 401/401 recorded taps identical). Live angles in `tap.py` and run summaries use v3 from the next run; `tap.py --replot T095` (T096, T098) re-scores the old runs with v3.
- Next, the user's choice: connect up the phones (calibration-tap pairing), or test the effect of objects on the table (phones, plates) on direction finding.

## Notes (user)
<!-- User's own section. Claude never edits anything here. -->
