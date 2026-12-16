---
id: T013
title: Light and medium taps beyond A with a 20 mV trigger - they trigger but cannot be timed
date: 2026-11-17
config: C7
status: info
headline: With the trigger lowered to 20 mV, all 10 light and medium taps beyond A were captured (peaks 21-47 mV on A), but at unity gain B saw only 12-23 mV - B's onset was found in 1 of 5 light taps, and medium taps came out as slow pushes with B first in 3/5 (wrong side). Software alone cannot make light taps usable, so gain is needed
---

_Entry written retrospectively on 15 Dec 2026 from the recorded data (`info.md`, `taps.csv`, raw captures) and the session chat of 17 Nov ("Piezo setup and wiring changes"). No observations were recorded. Numbers use the original (v1) onset method, like T011 and T012._

## Aim
In T011 taps had to be "basically a knock" to reach the 30 mV trigger. Two fixes were proposed: lowering the trigger in software (quick), and adding gain in hardware (the real fix). This test tries the quick fix: with the trigger at 20 mV, the lowest the diag noise allows (occasional spikes up to 15-19 mV), do light and medium taps trigger, and how big are they? The answer sets the gain for the hardware fix.

## Setup
Config **C7**, unchanged from T011/T012: workshop table, two discs 7.5 cm apart on A (GP26) and B (GP27), masking tape, channel C empty, unity gain. Firmware `cap-1.4` single-tap mode, 166.7 kS/s per disc, 20 ms pre / 30 ms post, **20 mV trigger** (30 mV in T011/T012). Code `files-8e5e46a84d`.
Command: `py tap.py light_taps pos=beyondA strength=light:5 pos=beyondA strength=medium:5 --thr 20 --config C7`.
Data: `C:\IoT\research\T013_light_taps\` (`info.md`, `taps.csv`, `data\cap_0001-0010.npz`, figures).

## Procedure
16:09, 5 min after T012. Taps 15 cm beyond disc A on the line through both discs: 5 light taps (caps 1-5), then 5 medium taps (caps 6-10). 10 captures, all counted as good.

## Physical observations
None recorded.

## Results
| Block | First | Peak mV A (range, median) | Peak mV B (range, median) | B onset found | A-to-B lags (us, + = A first) |
|---|---|---|---|---|---|
| light | A 5/5 | 23-47, 32 | 12-16, 14 | 1/5 | none credible (cap 3: +2450) |
| medium | A 2/5, B 3/5 | 21-32, 23 | 16-23, 18 | 4/5 | -244, -220, -616; cap 6: +1562 not credible |

- For comparison, firm taps at the same spot in T011 gave lags of +290 to +446 us.
- Noise 1.8 / 1.7 / 1.9 mV rms (A/B/C). No clipping. No capture was triggered by noise.
- In medium caps 6-8, A's onset fell 1.8-5.1 ms before the trigger; caps 7 and 8 rose slowly over several ms, with A and B moving in opposite directions (11-13 mV on A before the trigger). The light taps had no movement before the tap (under 1.5 mV).

![Typical taps per block, -6 to +12 ms](waveforms.png)

![Which disc starts first](arrival.png)

![Peak amplitudes per disc](amplitudes.png)

## Analysis
**Lowering the trigger lets light taps through, but only the near disc hears them.** All 10 taps triggered at 20 mV, and none of the captures was noise. But at unity gain, B (7.5 cm further from the tap) peaked at only 12-16 mV for light taps, too small for the onset picker in 4 of 5. A light tap at 15 cm can now be detected but not located.

**"Medium" taps were worse than light ones.** They gave smaller peaks on A (median 23 vs 32 mV) and three of the five were slow pushes rising over several ms, like the beyond-B knocks in T011 and T012. On a slow front the v1 onset method picks whichever disc crosses its own threshold first, which here was B in 3 of 5 taps: the wrong side, with lags of -220 to -616 us where about +300 to +450 us is expected. A sharp front matters more than force.

**20 mV is the floor.** The hands-off diag showed occasional spikes up to 15-19 mV, so the trigger cannot go much lower without false captures. The extra signal has to come from gain, which lifts light taps on both discs well above the noise. The 47 kOhm / 10 kOhm stage proposed in the chat gives x5.7, which would put B's light-tap peaks at ~70-90 mV and A's at ~130-270 mV.

**Limits.** 10 taps, one spot, one table; "light" and "medium" were judged by the user, not measured; v1 onset method.

## Decision & next
- Software alone is not enough: add the gain stage on A and B (47 kOhm OUT to -IN; 10 kOhm + 100 nF from -IN to GND; x5.7 above ~160 Hz, x1 at DC). This becomes config C8.
- Move to a new desk at the same time, then run a hands-off diag and re-set the trigger from the new noise level before any tap tests (T014 onwards).
- Fix the onset method so it does not favour the stronger disc (done later as metrics v2, introduced during T014-T015).

## Notes (user)
<!-- User's own section. Claude never edits anything here. -->
