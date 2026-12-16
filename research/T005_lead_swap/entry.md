---
id: T005
title: Lead swap A/C - electronics or disc?
date: 2026-11-17
config: C4
status: info
headline: The large, sharp response followed the A-corner disc to channel C, so channel A's electronics are not the cause; the A-corner disc responds 3-4x more than the C-corner disc
---

## Aim
A gave the largest, sharpest response wherever the tap was (T002, T003). Swap the A and C leads at the breadboard (discs not moved) to see whether that follows the channel (electronics) or the disc/position.

## Setup
Config C4: C3 with disc A's and disc C's leads swapped at the breadboard, so channel A = C-corner disc, channel C = A-corner disc. Firmware cap-1.0, 20/30 ms, 30 mV. Data: `C:\IoT\research\T005_lead_swap\`.

## Procedure
3 firm taps at the C corner, then 3 at the B corner (tags `tapped=discC` / `tapped=discB`, tags name the corner). 6/6 good.

## Physical observations
None recorded.

## Results
Early amplitude (first 1 ms), regrouped by disc:

| Tapped beside | A-corner disc | B disc | C-corner disc |
|---|---|---|---|
| C corner | 32 mV | 22 mV | 10 mV |
| B corner | 36 mV | 19 mV | 8 mV |

![Channel C (light grey) now carries the A-corner disc's large dip](waveforms.png)

## Analysis
The large, sharp dip moved to channel C with the A-corner disc, so it is the disc or its position, not channel A's circuit. The C-corner disc (the spare fitted in C2) is weakest even when tapped right beside it, which is why its start looked "gentle". The C1 observation "C most sensitive" referred to the original disc C.

## Decision & next
Swap the two discs' positions on the desk to separate disc from position (T006).

## Notes (user)
<!-- User's own section. Claude never edits anything here. -->
