---
id: T015
title: Light taps with both gain stages working - 31 kHz noise on B, no tap counted
date: 2026-11-18
config: C8
status: partial
headline: All 51 captures were rejected live as "desk not quiet" because B carries ~6 mV rms of 31 kHz electrical noise; re-scored with metrics v2 (15 kHz low-pass, shared onset threshold) the side is mostly right, but light taps have no sharp onset
---

## Aim
Repeat of T014 with B's gain stage rewired, using light taps (as actually tapped in T014).

## Setup
Config C8, both gain stages now as drawn (x5.7 above ~160 Hz). 30 nF disc on A, 26.9 nF disc on B, C empty; 7.5 cm apart on the dining table. cap-1.4 single-tap mode, 20 ms pre / 30 ms post, 30 mV trigger. Captured with code files-8e5e46a84d (metrics v1); re-scored with metrics v2 (`--replot T015 --discs AB`). Command: `py tap.py table3_two_disc "pos=beyondA strength=light:10" "pos=beyondB strength=light:10" "pos=middle strength=light:10" --config C8`. Data: `C:\IoT\research\T015_table3_two_disc\`.

## Procedure
Light taps beyond A, then beyond B, then middle. No capture counted, so the script never left block 1 and **all 51 captures are tagged beyondA**. The user moved spots by hand: caps 1-21 beyond A, from cap 22 beyond B, then middle after "around 10-15" more. The test was stopped after cap 51. Below, caps 22-31 are taken as beyond B and 38-51 as middle; 32-37 are left out as uncertain.

## Physical observations
- User: the results said the tap was not loud enough, so the block never switched, which was weird because the piezos were picking the taps up.
- User: there seemed to be a bias towards A. Even on the B side it said A when tapping quietly; louder taps on the B side were much more likely to read B.
- User: B's tape may press it down less than A's, which could make B's response vary (to adapt later).

## Results
Live (metrics v1): 51 captures, 0 counted, all "desk wasn't quiet". A and B peaks were nearly equal in most captures (e.g. 45/47, 96/95 mV).

Re-scored (metrics v2):

| Spot (from user's account) | Taps | First A / B | A-to-B lag, median (range), us | Peak mV A / B (median) |
|---|---|---|---|---|
| beyond A (caps 1-21) | 21 | 18 / 3 | +278 (-616 to +494) | 42 / 38 |
| beyond B (caps 22-31) | 10 | 0 / 10 | -379 (-2506 to -172) | 59 / 57 |
| middle (caps 38-51) | 14 | 5 / 9 | -214 (-3316 to +326) | 62 / 60 |

- Noise in the quiet window: B raw 5.7-6.2 mV rms (A 2.1-2.4); after the 15 kHz low-pass, A 0.8, B 1.2 mV rms.
- Caps 1 and 22 (checked by Claude): over 90 % of B's noise power is above 20 kHz, peaking around 31 kHz; A carries the same band, weaker.
- Light-tap waveforms (caps 1 and 22): A and B swing in opposite directions, rise slowly over 1-2 ms and start at nearly the same moment. There is no sharp front.

![Typical tap (one block: all captures are tagged beyondA)](waveforms.png)

## Analysis
The "desk wasn't quiet" rejections were not the desk. The quiet check rejected any capture with 5 mV rms or more of noise on any channel, and B's 31 kHz noise (5.7-6.2 mV rms) failed it by a whisker every time. This band is far above the tap content and is electrical: it is present with nothing touching the desk. The same noise also biased timing towards A, as the user saw. Each channel's onset threshold was 3 x its own noise, so about 18 mV on B against 7 mV on A. A light tap crossed A's line first even on B's side; a loud one cleared both at once.

This led to metrics v2 (`analysis\common.py`, 18 Nov):
- a causal 4th-order 15 kHz low-pass, identical on every channel, before all tap metrics;
- one onset threshold in mV shared by the discs in use (8 x the larger high-passed noise, crossed for 3 samples in a row);
- empty channels ignored (`--discs AB`).

After re-scoring, the side is mostly right (beyond A 18/21 A first, beyond B 10/10 B first). But the lags (median +278 / -379 us, with outliers past 2 ms) are 3-4x the travel-time lags later measured with sharp taps (T017, about +/-80-90 us). The waveforms show why: light taps flex the table slowly and both discs start almost together, so threshold timing mostly reflects which disc's swing grows faster. These are not arrival times.

Limits: tags wrong (spots assigned from the user's account; caps 32-37 dropped); light taps only.

## Decision & next
- Metrics v2 adopted for all tests from here (T014 and T015 re-scored).
- Why B picks up more 31 kHz than A is a hardware question for later (layout, a small cap across B's 47k, or the 2.2 nF anti-alias caps).
- Next: firm fingertip taps (T016).

## Notes (user)
<!-- User's own section. Claude never edits anything here. -->
