---
id: T006
title: Disc swap - disc or desk position?
date: 2026-11-17
config: C5
status: info
headline: Strength travels with the disc - S (original A) is strongest and W (spare) weakest in both positions; channel C then rested at ~1528 mV (leak on disc S)
---

## Aim
Separate disc from position: swap the strong and weak discs on the desk.

## Setup
Config C5: disc S (original disc A) moved to the C corner, disc W (the spare fitted in C2) to the A corner; breadboard leads left swapped from C4, so each corner feeds its usual channel again (A corner = ch A = W, C corner = ch C = S). Both re-taped the same way. Data: `C:\IoT\research\T006_disc_swap\`.

## Procedure
3 firm taps at the C corner, 3 at the B corner. 6/6 good.

## Physical observations
None recorded.

## Results
Whole-burst peaks by disc (mV):

| Tapped beside | Test | S | B | W |
|---|---|---|---|---|
| C corner | T005 | 34 | 26 | 25 |
| C corner | T006 | 39 | 44 | 22 |
| B corner | T005 | 44 | 39 | 32 |
| B corner | T006 | 57 | 53 | 28 |

Channel C (disc S) rested at ~1528 mV instead of ~1665 mV (about 135 mV low).

![Light grey (S at the C corner) has the large swing; pink (W) is smallest](waveforms.png)

## Analysis
S is strongest and W weakest in both positions, so the discs differ, not the desk position. The "early mV" summary figures were misleading here because that window starts at whichever disc the script picks first (B in all 6 taps). The resting-level drop on S fits a ~12 MΩ leak across the disc after it was peeled up and re-taped. Follow-up diagnostics: insulating the bare joints raised it to 1573 mV (~20 MΩ); lifting S off the desk left it unchanged (leak in the disc, lead or joints, not through the desk); channel C read 1672 mV with S unplugged (circuit fine). No multimeter to confirm.

## Decision & next
Disc-to-disc sensitivity spread (~3-4x) is a sensing finding in itself: discs must be matched or calibrated. S unplugged; continue with two discs (W + B) as C6 (T007).

## Notes (user)
<!-- User's own section. Claude never edits anything here. -->
