---
id: T003
title: Taped leads - is the pre-tap hump still there?
date: 2026-11-17
config: C3
status: info
headline: Pre-tap hump unchanged with all leads taped down (C-corner disc ~8 mV, A/B 2-4 mV), so the loose C lead was not its cause
---

## Aim
In T002 the C lead was seen swinging after taps. With all three leads now taped flat (C3), check whether the slow pre-tap hump and C's weak response are still there.

## Setup
Config C3 (C2 with leads taped flat). Firmware cap-1.0, 20 ms pre / 30 ms post, 30 mV trigger. Data: `C:\IoT\research\T003_taped_leads\`.

## Procedure
One firm fingertip tap ~1 cm outside each disc (A, B, C), on the line from the triangle centre. 3 captures, all good.

## Physical observations
Taps were lighter than in T002 (user).

## Results
| Tapped beside | Peak A/B/C (mV) | Early A/B/C (mV) | Hump (-16 to -6 ms) A/B/C (mV) |
|---|---|---|---|
| A | 31/26/25 | 17/11/17 | -1.9/-2.2/-6.1 |
| B | 33/31/26 | 29/14/15 | -0.8/-1.3/-3.1 |
| C | 39/35/33 | 37/24/23 | -2.6/-4.1/-8.0 |

T002 beside C for comparison: hump -2.4/-3.8/-8.8 mV. Noise 1.9/1.7/1.7 mV rms. Post-tap ringing 130-230 Hz on all discs together.

![Typical taps, -6 to +12 ms](waveforms.png)

## Analysis
The hump is the same size and pattern as with loose leads, so the swinging lead was not its cause. The ringing after the tap is the desk, common to all discs. "A first" in all three taps was partly the onset picker (it timed a separate event at about -12 ms in the beside-A tap, and A's sharp dip over C's slower rise in the beside-C tap). Only one tap per disc, so amplitudes are indicative only.

## Decision & next
Hump cause still open. Investigate why A responds largest wherever the tap is (T005, T006).

## Notes (user)
<!-- User's own section. Claude never edits anything here. -->
