---
id: T002
title: C2 baseline - sensor balance and gain sizing
date: 2026-11-14
config: C2
status: partial
headline: The 20 ms pre-trigger catches every tap (0 not_quiet, taps start up to 14.2 ms before the trigger), but the balance verdict (1.76) is not valid - a slow pre-tap hump, largest on C, fooled the onset picker. Light taps at 15 cm (30-41 mV) sit at the 30 mV trigger, so the front end needs a gain of at least ~6
---

_Entry written retrospectively on 15 Dec 2026 from the recorded data (`results.json`, `manifest.csv`, raw captures) and the session chat of 14 Nov ("Double-tap puck testing setup"). No observations were typed in the terminal; the physical observations below are the ones given in the chat._

## Aim
After T001, disc C was swapped for the spare disc and all three discs were re-taped (config C2). Three questions: (1) do the three discs now respond equally (balance)? (2) does the longer 20 ms pre-trigger catch the whole start of every tap? (3) how large are the largest and smallest realistic taps, to size the op-amp gain?

Pass criteria set before the run: balance (largest / smallest own-disc early amplitude) <= 1.15; at most 1 capture excluded as not_quiet. The gain range was for information.

## Setup
Config **C2**: discs in a ~7.5 cm equilateral triangle on the light home desk, new disc C, all discs re-taped, unity-gain front end, no anti-alias caps. Firmware `cap-1.0`, 500 kS/s aggregate (166.7 kS/s per channel, 2 us skew), 20 ms pre / 30 ms post, 30 mV trigger. Code `files-442c586ae7` (analysis module `analysis/c2_baseline.py`). Data: `C:\IoT\research\tests\T002_c2_baseline\` (45 captures in `data\`, `manifest.csv`, `results.json`, `figures\`).

The 30 mV trigger was set from a 10 s hands-off diag just before the run: largest deviation per 250 ms window A 12-14, B 13-18, C 15-19 mV.

## Procedure
Six blocks, 13:41-13:45, fingertip taps:
- Blocks 1-3: 5 firm taps ~1 cm outside disc A, then B, then C.
- Block 4: 10 firm taps 15 cm from the triangle centre towards disc A (angle 0).
- Block 5: 10 firm taps 30 cm from the centre, same direction.
- Block 6: 10 light taps at 15 cm, the lightest realistic tap.

45 captures, none flagged, none excluded.

## Physical observations
From the chat after the run (none typed at the prompts):
- "Sometimes the system thought that C was being tapped when A was, even though A had a higher peak."
- Light taps often did not trigger: "at the very end I was tapping as lightly as I could until the system captured it, so these values are the very bottom of its detection."
- The 30 cm taps were on the very edge of the table, and the desk is light and "a bit wobbly". The desk did not wobble noticeably before or during the taps.

## Results
| Check | Result | Criterion |
|---|---|---|
| Balance (own-disc early amplitude, median) | A 21.7, B 12.3, C 16.1 mV, ratio **1.76** | <= 1.15 - not valid, see Analysis |
| First arrival beside own disc | A 4/5, B 0/5, C 4/5 | info |
| not_quiet exclusions | **0** | <= 1 - pass |
| Tap start before trigger | median 3.8 ms, max 14.2 ms (usable 17 ms) | info - fits |

| Block | Largest peak per tap, min / median / max (mV) |
|---|---|
| beside A | 53 / 63 / 72 |
| beside B | 60 / 62 / 82 |
| beside C | 36 / 43 / 46 |
| firm 15 cm | 34 / 40 / 47 |
| firm 30 cm (table edge) | 66 / 81 / 112 |
| light 15 cm | 30 / 33 / 41 |

- Gain window from the script: G_max 13.3 (largest peak 112 mV against a 1.5 V usable swing), G_min 6.2 (200 mV target for the median light tap). At G = 5 and G = 11 none of these 45 taps would clip.
- C was reported "first" with an onset more than 4 ms before the trigger in **17 of 45** taps (beside A 1/5, beside B 3/5, beside C 4/5, firm 15 cm 3/10, firm 30 cm 3/10, light 3/10).
- Noise (quiet window, median): A 1.9, B 1.8, C 1.8 mV rms. No clipping, FIFO overflows or ring overruns.

![Each disc's early amplitude when tapped beside it (median and IQR). Not a valid balance measure in this test - see Analysis.](figures/balance.png)

![Largest peak of every tap at G = 1, per block, against the clipping levels at G = 5 and G = 11.](figures/gain_window.png)

![How far before the 30 mV trigger each tap starts. All inside the usable 17 ms.](figures/pretrigger.png)

## Analysis
**The pre-trigger change works.** No capture was excluded, and some taps started up to 14 ms before the trigger fired, which T001's 10 ms pre-trigger would have lost.

**The balance result is not real.** Real arrival differences between discs are under 1 ms, so an onset 4-14 ms before the trigger cannot be the tap. Three raw captures (caps 9, 14 and 37) were examined in the chat. All three show the same thing: a slow hump from about -16 to -4 ms, in the same direction on all three discs and always largest on C (~10 mV on C, ~3-4 mV on A and B), then ~2.5 ms of flat signal, then the real tap with a fast rise and the nearest disc dominating. The onset picker took C's hump as the start of the tap. The early-amplitude window then started at that false onset and mostly measured silence, so the 1.76 ratio and "B 0/5" say nothing about disc balance. Whole-burst peaks are not affected.

**What the hump is not.** A hands-off diag with the hand swept to within ~2 cm of disc C, disc A and the breadboard (without touching) changed the window maxima by only 1-2 mV, so it is not electrical pickup or air pressure from the hand. The hump only appeared when tapping, never in hands-off diags. Its cause was left open in this session. Later tests narrowed it down: taping the leads flat did not remove it (T003), and it was absent on the heavier workshop table (T011, T012), so the light desk flexing under the hand or arm is the most likely cause.

**Gain.** Light taps at 15 cm reached only 30-41 mV, right at the 30 mV trigger, and the lightest taps never triggered, so the real minimum gain is at least ~6 and probably more. The largest tap here (112 mV) allows up to ~13, but a very hard tap right beside a disc earlier the same day reached ~360 mV, which would clip above G ~4. Clipping mainly spoils amplitude; arrival times survive it. G ~10 was suggested as the target.

**Amplitude is not distance.** Firm taps at 30 cm gave larger peaks (median 81 mV) than at 15 cm (40 mV). The 30 cm taps were on the table edge of a light desk, which flexes far more than the middle, so this block measured "edge of a light desk" more than "30 cm away". The whole-burst peak was also largest on B in every distance block and on A in every beside-C tap, repeating T001's finding that the whole-burst peak follows desk ringing, not proximity. Arrival time, not amplitude, should be the basis for direction.

**Limits.** One light desk, one session; tap positions by eye; the analysis was not re-run after the onset fix, so all numbers here use the original onset method.

## Decision & next
- Keep 20 ms pre / 30 ms post.
- Analysis: remove slow movement before picking onsets (subtract a ~2 ms rolling average), since the hump lasts ~10 ms and a tap's start rises within ~1 ms.
- Re-measure balance once onsets are trustworthy; do not quote T002's 1.76.
- Hardware: add gain (G ~6-10) before light taps can be used; avoid tapping near the table edge, or tag the position.
- The planned gain change was not made next. The leads were taped flat first (C3, T003), and the gain stage was built later at G = 5.7 with the parts available (C8, T014).

## Notes (user)
<!-- User's own section. Claude never edits anything here. -->
