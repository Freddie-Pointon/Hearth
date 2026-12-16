---
id: T017
title: Sharp pen-end taps on the dining table - clean timing
date: 2026-11-18
config: C8
status: pass
headline: Pen-end taps give sharp fronts and correct timing - A first in 5/5 beyond A (+44 to +98 us), B first in 5/5 beyond B (-76 to -88 us), middle near zero; apparent speed ~800-1000 m/s
---

## Aim
Do sharp taps produce the travelling-wave front that soft fingertip taps lacked (T016)? This separates the effect of the tap from the effect of the table.

## Setup
Config C8 (gain x5.7 on A and B, 30 nF disc on A, 26.9 nF on B, C empty, dining table, 7.5 cm). cap-1.4 single-tap mode, 20 ms pre / 30 ms post, 30 mV trigger. Code files-efdb6fc268, metrics v2. Command: `py tap.py table3_sharp "pos=beyondA strength=nail:5" "pos=beyondB strength=nail:5" "pos=middle strength=nail:5" --discs AB --config C8`. Data: `C:\IoT\research\T017_table3_sharp\`.

## Procedure
5 sharp taps at each spot (beyond A, beyond B, middle; 15 cm). The tags say "nail", but the taps were made with the end of a pen. 15 captures, all counted by the script.

## Physical observations
- User: a sharp tap with the end of the pen worked perfectly.

## Results
| Spot | Usable taps | A-to-B lag, us (+ = A first) | Peak mV A / B (median) |
|---|---|---|---|
| beyond A | 5 | +44, +86, +92, +92, +98 | 391 / 542 |
| beyond B | 5 | -76, -76, -76, -82, -88 | 217 / 429 |
| middle | 4 | -10, +2, +56, +74 (mean +30) | 310 / 714 |

- Cap 12 (middle) excluded by hand: A peaked at 3.5 mV, B at 12 mV, and only B has an onset. It was probably a trigger on B's raw noise, not a tap. The script counted it because quality only requires an onset on one disc.
- No clipping (peaks 165-808 mV). Onset threshold 8.7-16 mV.
- Noise (quiet window, <15 kHz): A 0.8, B 1.4 mV rms; raw A 2.3, B 6.0 mV rms.
- Apparent speed over 7.5 cm: ~800-1000 m/s (T011 workshop knocks: ~170-290 m/s; T016 fingertip taps: no delay at all).

![Typical tap per spot](waveforms.png)
![Which disc starts first](arrival.png)

## Analysis
A hard tip launches a travelling bending wave with a sharp front, and the timing follows the geometry:
- the sign is correct in all 10 taps on the line;
- beyond B is tight (-76 to -88 us, about two samples of spread);
- the middle sits near zero (+/-75 us).

B is still the larger channel (1.4-2.4x A), but with sharp fronts the shared threshold no longer lets the bigger disc win. This confirms metrics v2 is fair between discs.

The lag scale is about 3-4x smaller than for the workshop knocks. Bending waves are dispersive: higher frequencies travel faster, and a pen tap carries much higher frequencies than a knuckle on a thicker, stiffer top. So the lag scale depends on both the surface and the tap, and any angle estimate needs per-surface (and per-tap-type) calibration.

With a maximum lag of only about 90 us (~15 samples), timing jitter of +/-20-30 us limits angular resolution to roughly +/-15-20 degrees near broadside for a two-disc pair.

Together with T016, this is the key finding of the session: on a solid table, tap localisation needs a sharp tap. Soft fingertip taps flex the whole top and carry no timing information.

Limits: 5 taps per spot; one table; the pen tip is not how users will tap.

## Decision & next
- Sharp onsets are needed for localisation; the pen tip is the easiest case and the reference from now on.
- Quality check: require an onset on every disc in use (would have rejected cap 12).
- Next: double taps with the pen (cap-1.4 double-tap mode, the T010 rerun), then localisation once a third disc is available.

## Notes (user)
<!-- User's own section. Claude never edits anything here. -->
