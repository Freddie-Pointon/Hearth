---
id: T011
title: Two discs on a heavier workshop table - does the surface change the lags?
date: 2026-11-17
config: C7
status: partial
headline: Sign flips correctly in every usable tap and the lags are about half T007's (A-B +290 to +446 us beyond A, -256 us beyond B), so the heavier table carries the wave ~2-3x faster; the pre-tap hump has gone, but taps had to be knocks
---

## Aim
Repeat of T007 (two discs in a line, taps beyond each disc and on the halfway line) on a different, heavier table, with fresh discs and identical mounting, to see whether the surface changes the response and the time differences.

## Setup
Config C7: workshop table (heavier than the home desk). Two discs from the remaining three (meter 27-30 nF; S broken and retired) on channel A (GP26, pin 31) and channel B (GP27, pin 32); channel C empty. 7.5 cm centre to centre, each held with the same amount of masking tape. Unity-gain front end as C1. Firmware cap-1.4 single-tap mode, 166.7 kS/s per disc, 20 ms pre / 30 ms post, 30 mV trigger. Command: `py tap.py table2_two_disc pos=beyondA strength=firm:5 pos=beyondB strength=firm:5 pos=middle strength=firm:5 --config C7`. Data: `C:\IoT\research\T011_table2_two_disc\` (info.md, taps.csv, data\cap_0001-0020.npz).

## Procedure
Tap spots 15 cm from the nearer disc: beyond A and beyond B on the line through both discs, and 15 cm out on the halfway line ("middle"). 5 good taps wanted per spot: 20 captures, 15 marked good by the script (beyond A caps 1-5, beyond B caps 6-14, middle caps 15-20).

## Physical observations
- Had to tap much harder than on the home desk, "basically a knock"; some taps hit the disc itself (cap 1 on A, caps 13-14 on B).
- One direct hit on B was reported as "C first".
- User: the arm was not on the desk in earlier tests either, so the pre-tap hump was more likely the light home desk than the arm.
- User: in the middle block, taps landing slightly nearer A reached A first, and vice versa.

## Results
| Spot | Usable taps | A-to-B lag (us, + = A first) | T007 (W-to-B) |
|---|---|---|---|
| beyond A | 4 (cap 1 hit disc A, clipped) | +290, +344, +368, +446 | +650 to +700 |
| beyond B | 2 (caps 8-12 slow knocks with no sharp onset; 13-14 hit disc B) | -256, -256 | -730 to -1006 |
| middle | 5 (cap 15 not quiet) | -70, -58, +140, +188, +212 (mean +82) | none usable |

- Peaks (mV, A/B): beyond A 54-99 / 19-25; beyond B (caps 6-7) 36-41 / 32-35; middle 42-55 / 21-49. A's disc is the stronger one.
- Noise 1.8 / 1.8 / 1.9 mV rms (A/B/C). Resting levels A ~1667, B ~1659, C ~1670 mV.
- Pre-tap hump (largest smoothed deviation, -16 to -3 ms): under 1.5 mV on both discs in 15 of 20 captures (T007: 17-23 mV on B, 4-5 mV on W).
- Apparent speed over the 7.5 cm spacing: ~170-290 m/s (T007 home desk: ~75-115 m/s).

![Typical taps per spot, -6 to +12 ms](waveforms.png)

## Analysis
The sign of the lag flips correctly in every usable tap, and the middle sits near zero, which T007 never managed. The lags are roughly half of T007's, so this table carries the wave about 2-3 times faster: the surface matters, and any angle estimate needs calibrating per table (or a timing method that does not depend on the speed). A stiffer, heavier table also moves less for the same force, which explains the knocks needed.

The pre-tap hump has gone in all clean taps. With the arm ruled out by the user, the light home desk flexing or rocking as a whole is the likely cause. The exceptions (caps 8, 9, 10, 12) are a different thing: a slow 23-41 mV dip on B (7-14 mV on A) with no sharp tap in it at all, so the trigger fired on the slow push of a knuckle knock.

The "C first" on a direct hit (cap 13) is a scoring artefact: each channel's onset is 20% of its own peak. On the empty channel C, 20% of ~9 mV of noise is under 2 mV, so a noise spike "started" at 34 us; B went rail to rail (0-3.3 V), so its 20% point (~330 mV) came later, at 164 us. The same amplitude dependence shows in the timing: A is the stronger disc and the lags lean towards A first (beyond A larger than beyond B; middle mean +82 us), matching the stronger-disc bias seen in T007.

Limits: only 2 usable taps beyond B; discs and mounting changed as well as the table; table material not recorded.

## Decision & next
- Surface changes the lag scale: record the table with every config and plan per-surface calibration.
- Sensitivity: add gain before more taps. 47 kOhm feedback, 10 kOhm + 100 nF (104) from -IN to GND on A and B: gain 5.7 for taps (above ~160 Hz), 1 at DC. Wiring drawn in chat 18 Nov.
- Software: stop scoring unplugged channels in single-tap mode; replace the 20%-of-own-peak onset with a method that does not favour the stronger disc.
- Still pending: the cap-1.4 double-tap rerun of T010.
- Next test: hands-off diag after the gain change, then repeat this test on the new desk (new config).

## Notes (user)
<!-- User's own section. Claude never edits anything here. -->
