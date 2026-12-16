---
id: T007
title: Two discs (W + B) - does the time difference flip sign?
date: 2026-11-17
config: C6
status: partial
headline: When the onset lands on the tap, the W-B lag has the right sign and a fairly consistent size (+650-700 us beyond W, -730 to -1006 us beyond B); the pre-tap hump spoils the rest
---

## Aim
Stepping stone before three discs: with two discs, is one time difference consistent and does it flip sign between the two ends of the line through the discs (and is it near 0 on the halfway line)?

## Setup
Config C6: W at the A corner on channel A (GP26), B at the B corner on channel B (GP27), 7.5 cm apart; S unplugged (channel C empty). Bare joints insulated with tape. Diag before the test: A 1665, B 1665 (after re-seating B), C (empty) 1672 mV; max deviation 13-15 / 18-20 / 19-27 mV. Firmware cap-1.0, 20/30 ms, 30 mV. Data: `C:\IoT\research\T007_two_disc\`.

## Procedure
5 firm finger taps at each spot, 15 cm from the nearer disc's centre: beyond W on the W-B line, beyond B on the same line, and on the perpendicular bisector (side away from the empty C corner). 18 captures, 15 good.

## Physical observations
In the middle block one tap hit B's lead (cap 13, 743 mV on B).

## Results
| Spot | Should lead | Correct | W-to-B lag (us) |
|---|---|---|---|
| beyondW | W | 4/5 | 686, 698, 650, 254 (1 unusable) |
| beyondB | B | 3/3 usable | -730, -1006, -826 (2 unusable) |
| middle | ~0 | 0 usable | onsets landed 8-10 ms before the tap |

Peaks: B about 2x W. Every unusable tap had its onset 8-16 ms before the trigger, mostly on B.

## Analysis
The core idea works: when the onset is on the tap itself the sign flips and the size is fairly repeatable. The slightly larger lag when B leads fits the known bias towards the stronger disc (B ~2x W). The pre-tap hump was present in every tap, good or bad: about 17-23 mV on B (it was ~4 mV on B in T003, before B was disturbed) and 4-5 mV on W, lasting from ~-15 to -3 ms. Its sign mostly followed the tap spot (down for beyondW, up for beyondB), pointing to something linked to hand position. The earlier hover test ruled out electrical pickup from the hovering hand; wrist or arm pressure on the desk is not ruled out.

## Decision & next
Hump cause still open (a ball drop with no hand on the desk would settle it). Moved on to double-tap detection (T008).

## Notes (user)
<!-- User's own section. Claude never edits anything here. -->
