---
id: T014
title: Two discs on the dining table with gain 5.7 - B's gain stage miswired
date: 2026-11-18
config: C8
status: fail
headline: A fired the trigger and read "first" in 29 of 30 taps at every spot because B's gain stage was wired wrong (B peaks 9-16 mV, at its noise level); no timing result
---

## Aim
Repeat of T011 (two discs in a line, taps 15 cm beyond each disc and 15 cm out on the halfway line) on a new table with the new gain stage (x5.7 on A and B), with more taps per spot than T011 (only 2 usable beyond B there).

## Setup
Config C8: solid wooden four-person dining table at a new location. 30 nF disc on channel A (GP26, pin 31), 26.9 nF disc on channel B (GP27, pin 32), channel C empty; 7.5 cm centre to centre, masking tape. Deviation from C8: **B's gain stage was wired wrong** (found by the user after this test and fixed before T015), so B was not at x5.7. Firmware cap-1.4 single-tap mode, 166.7 kS/s per disc, 20 ms pre / 30 ms post, 30 mV trigger. Captured with code files-8e5e46a84d; re-scored with metrics v2 (`--replot T014 --discs AB`, 18 Nov). Command: `py tap.py table3_two_disc "pos=beyondA strength=firm:10" "pos=beyondB strength=firm:10" "pos=middle strength=firm:10" --config C8`. Data: `C:\IoT\research\T014_table3_two_disc\`.

## Procedure
10 taps at each spot: beyond A, beyond B (15 cm from the nearer disc, measured with a ruler) and middle (15 cm out on the halfway line). 30 captures, all counted. The blocks were tagged "firm", but the user tapped as lightly as possible.

## Physical observations
- User: tapped as lightly as possible, so the taps are at the lower end (the "firm" tag is wrong).
- User: B was wired up wrong; found after the test.

## Results
| Spot | First (A/B) | Peak mV A / B (median) | Early mV A / B |
|---|---|---|---|
| beyond A | 10 / 0 | 31 / 9 | 20 / 6 |
| beyond B | 10 / 0 | 33 / 9 | 19 / 8 |
| middle | 9 / 1 | 32 / 16 | 19 / 15 |

- Noise (quiet window, <15 kHz): A 0.8, B 0.9 mV rms; raw A 2.2, B 2.6 mV rms.
- A fired the trigger in all 30 captures; peaks only just above the 30 mV trigger.
- First scoring (metrics v1, at capture time): B's peak 13-16 mV in 24 of 30 taps, the same as its hands-off noise (12-18 mV max deviation in the diag). Beyond B, A was 2.5-3.7x larger than B, roughly what x5.7 on A and x1 on B would give.

![Typical tap per spot](waveforms.png)

## Analysis
B delivered almost nothing above its noise, so A crossed every threshold first and "A first" says nothing about where the tap was. The A/B ratio beyond B fits B running at unity gain, which matches the wiring fault the user then found. B's resting level jumped from 1633 to 1679 mV while its stage was being wired, so a disturbed contact on B's input may also have played a part. A's taps were small too (about 6 mV from the disc before gain), because they were the lightest taps possible.

Limits: B miswired; strength tag wrong; no usable timing.

## Decision & next
- Rewire B's gain stage, then repeat (T015).
- Tag taps with the strength actually used.

## Notes (user)
<!-- User's own section. Claude never edits anything here. -->
