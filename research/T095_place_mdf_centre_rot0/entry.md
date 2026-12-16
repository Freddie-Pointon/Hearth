---
id: T095
title: First pen double-tap sweep on the MDF plank (C19) - near 12 cm and far 40-50 cm, plain plane-wave TDOA
date: 2026-12-12
config: C19
status: partial
headline: Untrained plane-wave angle on the grain-free MDF plank, 8 footstep misfires excluded - near median 12 deg, 27/31 double taps within +/-30 deg, none over 45 deg; far median 15 deg but only 20/33 within +/-30 deg and 9 over 45 deg. Footsteps trigger the 30 mV trigger. Re-scored with the later onset v3 picker (T096/T098): far 28/33 within +/-30 deg, none over 45 deg.
---

## Aim
First test on the new surface, a grain-free MDF plank (half a table tennis table). Does plain plane-wave TDOA (time difference of arrival: the B-A and C-A onset lags, no training) give the direction of pen double taps, which were chosen so that no learned model is needed for the video? Pen only, because the plank is livelier than the dining table and near / hard knuckle and finger taps clip, which distorts the amplitude features the learned model relies on; the plane-wave onsets come before any clipping.

## Setup
C19 (C18 hardware moved to the MDF plank, puck at its centre, gain x5.7 unchanged). `placement.py --rot 0 --pos mdf_centre --tools pen --config C19 --min-gap 180 --tags "surface=mdf"`: 12 angles every 30 deg x near (12 cm) and far x soft, medium, hard = 72 double taps, sweep order. Trigger 30 mV, 2nd tap 180-400 ms. No sharpness gate yet. Code files-e001509def, firmware cap-1.7a. Data: `C:\IoT\research\T095_place_mdf_centre_rot0\`. Scoring: `analysis/angle.py` (plane wave, side 10 cm), onsets metrics v2 as recorded.

## Procedure
72 events in sweep order, walking round the plank to reach each spot. Events 25, 26, 28, 43, 46, 52, 61 and 62 flagged bad after the run as footstep misfires (see Results).

## Physical observations
User: walking around the table sometimes set the recording off, so a few events are misfires (e.g. the first two at 300 deg near). The far spot was at roughly 40-50 cm from the centre (stated after the run).

## Results
Misfires vs real pen taps (tap 1, first 5 ms after the trigger):
| | Misfires (8) | Real pen taps (64) |
|---|---|---|
| Largest peak, any disc | 26-65 mV | 260-1658 mV |
| Peak above 2 kHz (4th-order high-pass) | 10-12 mV | 181-1233 mV |
| Above 2 kHz / below 200 Hz | 0.26-0.47 | 2.8-67 |

Excluding them changes the scores very little (the 1.5 ms onset-spread gate had already dropped 6 of the 8).

Plane-wave angle per double tap, misfires excluded:
| | Near (12 cm) | Far (40-50 cm) |
|---|---|---|
| Double taps scored | 31 | 33 |
| Median error, v2 as recorded | 12 deg | 15 deg |
| Within +/-20 / +/-30 deg | 22 (71 %) / 27 (87 %) | 19 (58 %) / 20 (61 %) |
| Over 45 deg | 0 | **9** (at 120, 180, 270 far x2-3, 210 and 240 far x1) |
| Re-scored with onset v3 (T096/T098): median / within +/-30 / over 45 | 14 deg / 27 (87 %) / 2 | 10 deg / 28 (85 %) / **0** |

Other results: tap 1 and tap 2 of a double agree to a median of 6 deg; ringing dies after 30-80 ms (dining table T082: median 166 ms). Real taps with no 2nd tap found: events 17, 18 (60 far), 68, 69 (330 near).

![Typical event per spot](double_overview.png)

## Analysis
On a grain-free surface the untrained plane-wave estimate works well for near pen taps and is already better than the dining-table knuckle runs (untrained median 18-26 deg, T082/T089). Near errors are repeatable rather than random - tap 1 and tap 2 agree to 6 deg and a block's three doubles land close together - and even spots pointing straight at a disc are off (0 deg +17, 120 deg -20, 240 deg -18), which points to fixed per-disc onset offsets that a short calibration could remove.
The far failures are real taps, not misfires. Their cause was found in T096 (a small ripple ahead of the main arrival caught on some discs but not others), and the v3 picker removes all nine.
Footsteps on the floor reach the plank and cross the 30 mV trigger. They are easy to separate from pen taps (15x gap above 2 kHz), which led to the sharpness gate used from T096.
Limits: one placement; tap strength labels not analysed; far distance estimated (40-50 cm) and not marked on the template.

## Decision & next
- Pen-only plane-wave TDOA is worth pursuing on this table; keep gain x5.7.
- Add a live sharpness gate to reject footsteps (`tap.py --sharp-gate 50`), then repeat (T096).
- Look at the far-tap waveforms to see why some far taps fail (done in T096).

## Notes (user)
<!-- User's own section. Claude never edits anything here. -->
