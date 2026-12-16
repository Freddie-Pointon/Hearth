---
id: T012
title: Second run of the two-disc test on the workshop table - beyond-B knocks are slow pushes
date: 2026-11-17
config: C7
status: info
headline: Same protocol as T011, 5 min later. Beyond A, A was first in 5/5 but B too small to time in 4/5; beyond B only 3 credible lags (-280, -298, -280 us), and 4 of 5 taps there were slow 5-10 ms pushes, not sharp taps; middle lags -166 to +122 us around zero. No pre-tap hump before the sharp taps
---

_Entry written retrospectively on 15 Dec 2026 from the recorded data (`info.md`, `taps.csv`, raw captures) and the session chats of 17 Nov ("Piezo setup and wiring changes", "Insulating tape and bench test"). Why the test was repeated was not recorded; it was most likely to get more usable taps beyond B (T011 had only 2). Numbers use the original (v1) onset method, like T011._

## Aim
A second run of the T011 protocol, with no change to the setup: two discs in a line on the heavier workshop table, taps beyond each disc and on the halfway line. Does the timing repeat, and can usable taps be got beyond B?

## Setup
Config **C7**: workshop table (heavier than the home desk, material not recorded), two discs (27-30 nF) on channel A (GP26) and channel B (GP27), 7.5 cm centre to centre, the same amount of masking tape on each; channel C empty. Unity-gain front end. Firmware `cap-1.4` single-tap mode, 166.7 kS/s per disc, 20 ms pre / 30 ms post, 30 mV trigger. Code `files-8e5e46a84d`.
Command: `py tap.py table2_two_disc pos=beyondA strength=firm:5 pos=beyondB strength=firm:5 pos=middle strength=firm:5 --config C7`.
Data: `C:\IoT\research\T012_table2_two_disc\` (`info.md`, `taps.csv`, `data\cap_0001-0015.npz`, figures).

## Procedure
16:04-16:05, 5 min after T011. Firm taps 15 cm from the nearer disc: beyond A (caps 1-5), beyond B (caps 6-10) and 15 cm out on the halfway line (caps 11-15). 15 captures, all counted as good by the script.

## Physical observations
None recorded for this test. In the next chat the user reported that, after insulating the wires and moving to the new bench, the pre-tap hump was no longer there.

## Results
| Spot | First | Usable A-to-B lags (us, + = A first) | Peak mV A / B (median) |
|---|---|---|---|
| beyond A | A 5/5 | +386 (cap 4); B had no onset in caps 2, 3, 5; cap 1 lag +3212 not credible | 36 / 15 |
| beyond B | B 3/5 | -280, -298, -280 (caps 6-8); caps 9-10 onsets 8.4 and 12.1 ms apart, not credible | 41 / 36 |
| middle | A 2/5, B 3/5 | -58, +56, +122, -166, -106 (mean -30) | 39 / 29 |

- Peaks 13-76 mV, no clipping. Noise 1.9 / 1.8 / 2.0 mV rms (A/B/C). Resting levels A ~1667, B ~1659 mV in every capture.
- Pre-tap hump (largest 0.5 ms-smoothed deviation from -16 to -3 ms, as in T011): under 1.5 mV on both discs in 9 of the 10 captures beyond A and in the middle (cap 5: 4.4 mV on A).
- Beyond B, caps 6, 7, 9 and 10 have 10-21 mV of movement before the trigger. This is not the T002/T007 hump: it runs straight into the tap with no flat gap, A and B move in opposite directions, and the rise takes 5-10 ms. It is the tap itself arriving as a slow push that crossed 30 mV only late.

![Typical taps per spot, -6 to +12 ms](waveforms.png)

![Which disc starts first](arrival.png)

![Peak amplitudes per disc](amplitudes.png)

## Analysis
**The timing repeats where the taps are sharp.** Beyond B, the three credible lags (-280 to -298 us) match T011's -256 us, and the middle again sits around zero (mean -30 us here, +82 us in T011). Beyond A, A was first in every tap, but B's signal (13-17 mV) was too small for the onset picker in most taps, so only one lag (+386 us) could be measured. T011 had +290 to +446 us there.

**Beyond B the taps were slow pushes.** In 4 of 5 taps the signal rose over 5-10 ms rather than within ~1 ms, so the onset landed several ms before the trigger (-6.7 to -7.7 ms in caps 6, 7 and 10). Caps 6 and 7 still give a lag of the right sign and size, because both discs moved together on the slow front. In caps 9 and 10 the picker found B's onset on a different part of the waveform, 8-12 ms from A's, which is not a real arrival difference. This is the same "slow push of a knuckle knock" seen in T011's caps 8-12: at unity gain on this stiff table, a tap hard enough to trigger tends to be a push, and a push has no sharp front to time.

**The pre-tap hump has gone.** None of the sharp taps shows the slow, same-direction hump that preceded taps on the light home desk (T002, T007). This repeats T011. It points to the light desk itself rather than the leads, since T003 had already shown that taping the leads did not remove it. The disc mounting also changed between the two tables, so the table is the likely cause but not the only possible one.

**B rests low.** B sat at ~1659 mV against A's ~1667 mV in every capture, just under the 1660-1670 mV target, as in T011. A small leak on B's input is possible; it was carried forward as something to watch.

**Limits.** 5 taps per spot; few credible lags beyond A and B; the stronger-disc bias of the v1 onset method (noted in T011) still applies; table material not recorded.

## Decision & next
- No new decision: T012 confirms T011's lag scale and sign on this table, with the same weak-tap problem.
- Taps need more signal before they can be timed reliably. Try a lower trigger first (T013, 20 mV), then add gain (C8).
- Keep watching B's resting level.

## Notes (user)
<!-- User's own section. Claude never edits anything here. -->
