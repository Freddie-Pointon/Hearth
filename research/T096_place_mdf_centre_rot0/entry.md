---
id: T096
title: Repeat of T095 with the footstep gate - and why far pen taps fail (early ripple)
date: 2026-12-12
config: C19
status: partial
headline: The sharpness gate rejected 7 footsteps live and no real tap. Near improved (median 10 deg, 36/36 double taps within +/-30 deg) but far was worse than T095 (median 37 deg, 16/35 within +/-30 deg, 11 over 45 deg), at different spots. Cause found in the waveforms - a 10-20 mV ripple 300-600 us ahead of the main arrival, caught on some discs but not others. A shared threshold at 15 % of the tap's peak (onset v3) fixes it - far within +/-30 deg 46 % -> 89 %, none over 45 deg.
---

## Aim
Repeat of T095 with footsteps rejected at capture time, to get a clean second run of the same sweep and see whether the far failures repeat at the same spots.

## Setup
C19 as T095. `placement.py --rot 0 --pos mdf_centre --tools pen --config C19 --min-gap 180 --sharp-gate 50 --tags "surface=mdf"`. New in `tap.py` / `placement.py`: `--sharp-gate 50` - tap 1 is high-passed at 2 kHz (4th-order Butterworth) and must exceed 50 mV within 5 ms of the trigger, otherwise the event is saved, flagged bad with a note, and not counted. Code files-29be1f98db, firmware cap-1.7a. Data: `C:\IoT\research\T096_place_mdf_centre_rot0\`.

## Procedure
72 double taps in sweep order (79 events including rejections), walking round the plank as in T095. Far spots at 40-50 cm.

## Physical observations
User: the gate changes were effective (walking no longer counted).

## Results
Gate: 7 events rejected (1, 2, 3 at 0 deg near; 22, 23, 24 at 90 deg near; 55 at 240 deg near) with 11-24 mV above 2 kHz and peaks up to 77 mV. Softest real pen tap in T095: 181 mV above 2 kHz. Real taps with no 2nd tap found: events 41, 60, 61, 64, 70, 72, 75 (64, 70, 75 are hard near taps above 1.2 V).

Plane-wave angle per double tap:
| | Near (12 cm) | Far (40-50 cm) |
|---|---|---|
| Double taps scored | 36 | 35 |
| v2 as recorded: median / within +/-20 / +/-30 / over 45 | 10 deg / 31 (86 %) / 36 (100 %) / 0 | **37 deg** / 11 (31 %) / 16 (46 %) / **11** |
| Onset v3 (15 %): median / within +/-20 / +/-30 / over 45 | 12 deg / 27 (75 %) / 34 (94 %) / 0 | 16 deg / 24 (69 %) / 31 (89 %) / **0** |

Failing far spots (v2): 90, 210, 240, 270, 300 deg here vs 120, 180, 270 deg in T095. Near biases (v2, median per spot) repeat at 0 deg (T095 +17, T096 +16), 30 deg (+11, +13) and 180 deg (+27, +26) but not at 120 deg (-20, +9) or 270 deg (-31, 0).

Waveform investigation (T095 + T096 real taps, per tap):
| | Threshold onset fires before the 20 %-of-peak point (median) | Spread of that lead across the three discs (median) |
|---|---|---|
| Near, error <= 20 deg | 126 us | 96 us |
| Far, error <= 20 deg | 171 us | 108 us |
| Far, error > 45 deg | **276 us** | **231 us** |

Wave speed fitted to the good near taps: 615 m/s, so the whole arrival spread across the 10 cm triangle is at most ~160 us.

![Start of each tap, y zoomed to 25 % of the peak. Top: near and far taps that worked; bottom five: far taps that failed. Dashed = onset picked (v2), dotted = 20 % of each disc's own peak. A pink, B dark grey, C light grey.](far_onsets.png)

Onset pickers compared on the same taps (T095 + T096, per tap):
| Picker | Near: median / within +/-20 / over 45 | Far: median / within +/-20 / over 45 |
|---|---|---|
| v2 fixed threshold (~10 mV) | 11 deg / 78 % / 3 | 23 deg / 44 % / 42 |
| Shared 10 % of the tap's peak | 18 deg / 63 % / 6 | 11 deg / 72 % / 4 |
| **Shared 15 % of the tap's peak (v3)** | 14 deg / 73 % / 3 | 12 deg / 65 % / 1 |
| v2, re-picked at 15 % only if onsets spread > 200 us | 11 deg / 74 % / 3 | 12 deg / 65 % / 18 |

## Analysis
The gate works: footsteps sit at the noise level above 2 kHz, so the 50 mV gate has a ~4x margin on both sides, and blocks now fill with real taps.
Far taps failed at different spots from T095, so the cause is not a fixed feature of the table. The waveforms show a small ripple (10-20 mV) reaching all three discs at about the same time, 300-600 us before the main arrival. The v2 threshold (~10 mV) sits right at its level, so it is caught on some discs and missed on others; a disc that catches it gets an onset up to ~500 us early, against a whole expected spread of ~160 us, and the direction is lost. Whether it crosses depends on tap strength and spot, which explains the run-to-run change. Near taps are unaffected because their main arrival is far larger and comes sooner. Hypothesis, not tested: a faster wave type travelling in the plane of the plank, ahead of the bending wave that carries the main arrival.
Raising the shared threshold to 15 % of the tap's largest early high-passed peak skips the ripple. Re-picking only when the onsets are physically too far apart fails, because a ripple caught on all three discs gives a plausible spread. The cost of v3 is on near taps (median 11 -> 14 deg), where the much stronger nearest disc crosses a higher threshold sooner. Limit: the 15 % setting was chosen on these two runs, so it needed confirming on fresh data (done in T098).

## Decision & next
- Keep `--sharp-gate 50` for all pen runs (off for knuckle / finger, which are much less sharp).
- Adopt the 15 % shared threshold as onset v3 once confirmed on a run it was not tuned on: T098.

## Notes (user)
<!-- User's own section. Claude never edits anything here. -->
