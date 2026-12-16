---
id: T016
title: Firm fingertip taps on the dining table - no timing information in the signal
date: 2026-11-18
config: C8
status: info
headline: Firm fingertip taps only flex the whole tabletop (~200 Hz, A and B within 0-30 us of each other at every spot), so "first" follows the bigger disc - B in 28 of 30 taps
---

## Aim
Repeat of T015 with firm fingertip taps (not knocks) and metrics v2, to get sharper onsets now that the gain stage makes knocks unnecessary.

## Setup
Config C8 (gain x5.7 on A and B, 30 nF disc on A, 26.9 nF on B, C empty, dining table). cap-1.4 single-tap mode, 20 ms pre / 30 ms post, 30 mV trigger. Code files-efdb6fc268, metrics v2. Command: `py tap.py table3_firm "pos=beyondA strength=firm:10" "pos=beyondB strength=firm:10" "pos=middle strength=firm:10" --discs AB --config C8`. Data: `C:\IoT\research\T016_table3_firm\`.

## Procedure
10 firm fingertip taps at each spot (beyond A, beyond B, middle; 15 cm). 30 captures, all counted.

## Physical observations
- User: now the results basically all read B.

## Results
| Spot | First A / B | A-to-B lag, median (range), us | Peak mV A / B (median) |
|---|---|---|---|
| beyond A | 1 / 9 | -478 (-1618 to +92) | 51 / 63 |
| beyond B | 0 / 10 | -1060 (-2992 to -892) | 45 / 69 |
| middle | 1 / 9 | -1150 (-1462 to +116) | 62 / 94 |

- B fired the trigger in 29 of 30 captures. Shared onset threshold 8.3-16 mV.
- Noise (quiet window, <15 kHz): A 0.8, B 1.5 mV rms; raw A 2.3, B 6.1 mV rms.
- Two middle captures are outliers: cap 23 (B 726 mV) and cap 24 (A 265 mV, A first). They are probably taps that landed near a disc or its lead (not reported).
- Caps 2, 16 and 26 (one per spot, checked by Claude):
  - **Same waveform at every spot.** A slow swing with 50 % of the power below 160-240 Hz and 90 % below 240-400 Hz.
  - **No fast front.** The 2-15 kHz band contains only noise (+/-2-4 mV) on both channels.
  - **No measurable delay.** Cross-correlating A and B gives 30, 0 and 6 us.
  - **Opposite polarity.** As in T015, A and B swing in opposite directions.

![Typical tap per spot](waveforms.png)
![Which disc starts first](arrival.png)

## Analysis
A firm fingertip tap on this solid table mainly excites the top's low bending mode. Both discs sit inside the same motion, so they move together and differ only in size. With no time difference in the signal, the onset is decided by amplitude: the bigger, faster-growing swing crosses the threshold first. B is now the bigger channel, even beyond A (63 vs 51 mV), probably through better coupling under its tape. That gives "B first" almost everywhere and lags of 1-3 ms, far more than a wave could take to cross 7.5 cm. T015 leaned the other way only because A and B happened to be balanced there.

The shared threshold in metrics v2 is working as intended (no noise rejections, both discs scored alike). It cannot create an arrival time that is not in the signal.

The opposite polarity is most likely one disc's leads reversed on the breadboard. It is harmless for threshold timing, but cross-correlation needs to allow for a sign flip.

Limits: three captures inspected in detail; outliers 23-24 unexplained.

## Decision & next
- Soft fingertip taps on a solid table carry no usable timing at 7.5 cm spacing.
- Next: sharp taps with a hard tip (T017), to separate the tap from the table.

## Notes (user)
<!-- User's own section. Claude never edits anything here. -->
