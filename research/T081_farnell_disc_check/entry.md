---
id: T081
title: Farnell discs F1-F3 - capacitance and leakage on the meter
date: 2026-12-10
config: - (bench, discs loose)
status: pass
headline: Three new Farnell discs are closely matched (14.2-15.0 nF, max/min 1.06 vs 1.20 for the discs in use) and none leaks (resistance OL on all three). About half the capacitance of the old discs; the front end suits them, but tap levels and headroom must be checked once fitted (T082).
---

## Aim
Check the three new Farnell piezo discs before fitting them under the puck feet: are they matched to each other, and is any leaky (disc S leaked at ~12 MOhm and shifted its channel's resting level; P2b still reads ~190 MOhm, unsteady)? Open item from the 7 Dec build log.

## Setup
Discs loose on the bench, labelled F1, F2, F3. Same multimeter as the earlier disc readings (P2b 30.4 nF, P3 26.4 nF, P4 25.4 nF). Farnell part number and disc diameter not recorded (user: "a bit smaller" than the old discs). No code, no captures.

## Procedure
Capacitance range, then highest resistance range, once per disc.

## Physical observations
User: the results look good. Resistance recorded as "eol", read here as OL / open circuit (no measurable leak).

## Results
| Disc | Capacitance (nF) | Resistance |
|---|---|---|
| F1 | 15.0 | OL |
| F2 | 14.2 | OL |
| F3 | 14.4 | OL |
| **Spread** | mean 14.5, range 0.8 nF (5.5 %), max/min 1.06 | all open |
| Old discs in C11-C15 | P2b 30.4, P3 26.4, P4 25.4 (max/min 1.20) | P2b ~190 MOhm unsteady; P3, P4 open |

## Analysis
The new discs match each other much better than the set they replace and none shows leakage, so the resting-level shifts seen with S and P2b should not recur.
Capacitance is about half that of the old discs (14.5 vs ~27 nF), as expected for a smaller disc. Effect on the front end (1 MOhm bias, unity buffer, x5.7 gain stage):
- Bias high-pass corner 1/(2 pi x 1 MOhm x 14.5 nF) = 11 Hz (was ~6 Hz). The gain stage already falls to x1 below ~160 Hz and model features are low-passed at 2 kHz, so this makes no practical difference.
- Disc impedance at 2 kHz ~5.5 kOhm, far below the 1 MOhm bias and the op-amp input; the 10 kOhm series resistor and clamps are unaffected.
- Signal size cannot be predicted from capacitance alone. For a disc squeezed under a foot, charge follows force, so voltage (= Q/C) may come out larger than before; flexing of a smaller disc may give less. Previous median peaks reached ~930 mV on B at x5.7, so clipping is possible if levels rise.
Limits: capacitance match does not show the discs are equally sensitive (piezo material and seating also matter) - that is tested in the puck. One reading per disc; part number and datasheet tolerance not yet checked.

## Decision & next
- All three discs accepted. Keep P2b, P3 and P4 bagged and labelled as a fallback until the new discs pass in the puck.
- Centre each disc in its foot pocket the same way (the pockets were sized for the larger discs); a loose, off-centre disc is the seating problem T071-T076 pointed to.
- Fitting them = new config (C16). T082: six-spot knuckle double-tap test on the frame with the T080 acceptance criteria (ringing dies within ~200 ms, >= 28/30 real 2nd taps, no channel above 1.5 V) plus channel medians within 2x. If a channel clips, lower that channel's gain (47 kOhm -> 22 kOhm gives x3.2). T083: lift, reseat and repeat.

## Notes (user)
<!-- User's own section. Claude never edits anything here. -->
