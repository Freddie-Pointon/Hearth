---
id: T101
title: Foot double tap vs table double tap - can a tap on one of Hearth's feet be told apart?
date: 2026-12-13
config: C20
status: pass
headline: One peak-ratio rule separates every foot double tap from every table double tap - top disc / second disc (geometric mean of both taps) 2.58-6.40 on the feet vs 1.05-1.78 on the table (gap x1.45, threshold 2.15); the tapped foot is also identified 19/19
---

## Aim
Find a "settings" gesture for Hearth that cannot be mistaken for a speaker-selection double tap and needs no extra hardware or added delay. The user ruled out tapping the top of Hearth (the electronics are there), so the candidate is a double tap on one of Hearth's three feet. Question: does a foot double tap look clearly different from a table double tap, so that one simple rule can tell them apart - including the hardest case, a table tap right next to a foot?
Pass criterion (agreed 13 Dec): one threshold separates all foot double taps from all table double taps with a clear margin.

## Setup
Config C20 = C19 + LED ring wired into the printed LED holder and recalibrated (LED 19 at 0 deg; firmware `LED0_DEG = 285`, `LED_DIR = -1`). Diag before the session (12:55): base counts 2068 / 2069 / 2073, max deviation 13 / 12 / 18 mV (C19: 2067 / 2068 / 2071, 13 / 13 / 17). Firmware cap-1.7a, code files-d83d901143.
Command: `py tap.py foot_vs_table ... --double --thr 30 --min-gap 180 --config C20` (as T099 but **sharpness gate off**, so nothing was discarded). Data: `C:\IoT\research\T101_foot_vs_table\`.

## Procedure
Pen double taps, five blocks: foot A (8), foot B (8), foot C (8), table 3-5 cm from a foot (12, about 4 beside each foot), table far (10). Both table blocks were done as a rough circular sweep (true angles not recorded).

## Physical observations
- Hearth fired while the user walked round to tap feet B and C, so the first couple of events in those blocks are misfires (events 9-11 and 17-18).
- The near and far table taps went round in a rough circle, not at exact positions.

## Results
46 events, 36 detected as double taps. Misfires excluded from the comparison: 9, 11, 18 (not double), 10 and 17 (double, but 20-100 mV peaks; 10 had a 399 ms gap). Event 11 was a slow knock (B 1139 mV) with no high-frequency content.

Score = (largest disc peak / second-largest disc peak), as the geometric mean over tap 1 and tap 2 (raw peaks, mV):

| Group | Double taps | Score | Tap 1 ratio | Tapped disc on top in both taps | Sharpness (mV > 2 kHz) |
|---|---|---|---|---|---|
| Foot A | 8 | 3.25-6.40 | 3.4-7.9 | 8/8 (A) | 141-310 |
| Foot B | 5 | 3.76-5.64 | 3.8-5.0 | 5/5 (B) | 76-156 |
| Foot C | 6 | 2.58-3.15 | 2.5-2.7 | 6/6 (C) | 82-182 |
| Table, 3-5 cm from a foot | 7 | 1.05-1.78 | 1.1-1.7 | - | 679-1301 |
| Table, far | 8 | 1.06-1.68 | 1.0-1.6 | - | 285-1149 |
| Walking misfires | 2 (+3 single) | 1.33-1.62 | 1.1-1.5 | - | 10-12 |

- **Separation:** lowest foot score 2.58 (foot C) vs highest table score 1.78 (table close to foot A): gap x1.45. Geometric midpoint **2.15** -> 19/19 foot and 15/15 table double taps classified correctly. On the second tap alone the margin is smaller (foot minimum 1.9, event 2), which is why both taps are combined.
- **Which foot:** the tapped disc is the largest in both taps of every foot double tap (19/19), so the foot is identified too.
- **Gain normalisation does not help:** dividing each disc by its median far-table peak (A 536 / B 415 / C 521 mV) shrank the gap to x1.24, because disc A clips at about 1635 mV on foot-A taps.
- **Arrival spread is not usable:** foot 400-8902 us vs table 38-406 us, plus one table tap at 4918 us (event 25, onset picked on a weak channel), so the two overlap at about 400 us.
- **Sharpness gate (as run live in puck_bridge, 50 mV):** every real foot double tap passes (76-310 mV); all five walking misfires would have been rejected (10-12 mV). Foot B and C taps are much less sharp than table taps (76-182 vs 285-1301 mV), so the gate margin for foot taps is smaller (76 vs 50 mV).
- **Ringing:** foot taps ring longer (blocks' medians 143-153 ms vs 54-65 ms for table taps), but the ranges overlap (24-180 vs 35-104 ms).
- **Double-tap detection:** only 7/12 close-table and 8/10 far-table events were detected as double; two of the detected close-table gaps sat exactly at the 180 ms minimum, so some second taps probably came faster than 180 ms and were ignored as ringing (not confirmed).
- **Direction finding after foot tapping:** the table sweeps still came out in order around the circle (close: 342, 354, 37, 103, 133, 161, 184, 237, 262, 268, 279, 333 deg; far: 340, 1, 52, 90, 172, 225, 257, 295, 317, 32 deg), and tap 1 vs tap 2 disagreement had a median of 2 deg (max 27). There are no true angles, so this is a sanity check only.

![Peak-ratio score per double tap, feet in pink, table and misfires in grey; dashed line = 2.15 threshold](foot_score.png)

## Analysis
A tap on a foot drives that foot's disc almost directly, while the other two only receive what travels through the frame and the table, so one disc dominates (2.5-8x the next). A table tap, even 3-5 cm from a foot, reaches all three discs through the MDF and stays within 1.8x. The rule needs only the peaks Hearth already measures, and works after the capture, so it adds no delay to normal double taps.
Foot C gives the smallest ratios (2.5-3.2), the closest group to the threshold: on C-foot taps disc A still reaches 166-407 mV against C's 410-1476 mV. Why A picks up more of a C-foot tap than the other pairings is not established here.
Limits: one session, pen only, one person; 19 foot and 15 table double taps; table taps no closer than about 3 cm to a foot, and none on the foot's own rim; finger taps on a foot not tested; repeated foot taps could shift a foot's contact (T071-T076), not measured here beyond the sweep sanity check.

## Decision & next
- Use **"double tap on any foot" as the settings gesture**: double tap, the same disc largest in both taps, score >= 2.15 and tap 1's largest peak >= 300 mV -> a foot gesture on that foot (not sent as a speaker selection). The sharpness gate stays on.
- Implemented on the laptop (bridge) only - no firmware change, no added latency.
- Next (user to decide): live check of the gesture once the settings are built, including finger taps on a foot and table taps closer than 3 cm.

## Notes (user)
<!-- User's own section. Claude never edits anything here. -->
