---
id: T001
title: Label check - dry run of the whole loop
date: 2026-11-14
config: C1
status: partial
headline: Wiring correct (A = GP26, B = GP27, C = GP28) - largest early response on the tapped disc in 27/27 good taps; first arrival 22/27, block B 7/10 misses the 8/10 rule because threshold onsets favour the most sensitive disc (C)
---

## Aim
Two things at once. (1) A dry run of the whole test loop (capture -> observations -> clipboard "done" -> entry -> workbook) before any real measurement depends on it. (2) Check that each disc is wired to the channel it is labelled as: A = pin 31 (GP26 / ADC0), B = pin 32 (GP27 / ADC1), C = pin 34 (GP28 / ADC2). Every later localisation test assumes this mapping, so it has to be settled first.

## Setup
- Config **C1**, no deviations.
- Burst capture: 500 kS/s aggregate = 166.7 kS/s per channel, 2 us inter-channel skew (corrected in analysis), 10 ms pre-trigger + 40 ms post-trigger, trigger threshold 45 mV from each channel's baseline.
- Threshold choice: smoke tests earlier the same day (not recorded as tests) gave a hands-off noise floor of 11-26 mV (max per 250 ms window) and taps ~3 cm outside a disc of 55-105 mV. 45 mV sits between the two; 80 and 150 mV missed most taps.
- Code: captured with `files-4ce9d38bc8` (firmware `cap-1.0`, MicroPython v1.29.0). Re-analysed the same day with the revised analysis described under Analysis. That run's analysis version was not recorded; the runner now stores it in `results.json`.
- Data: `C:\IoT\research\tests\T001_label_check\` (30 raw captures in `data\`).

## Procedure
- 3 blocks, tagged `near=A`, `near=B`, `near=C` (`strength=firm`), 12:47-12:49.
- Per block: 10 firm fingertip taps ~1 cm outside the disc's outer edge, on the line from the triangle centre through the disc. Tap positions judged by eye.
- One tap per arm, with ~1 s between taps for the desk to settle. 30 captures, none flagged by hand.

## Physical observations
None recorded: every "anything odd?" prompt was left blank.

## Results

| Tapped beside | Good taps | First arrival on tapped disc | Largest early amplitude (1 ms) | Largest whole-burst peak (normalised) | Median arrival after first, A / B / C (us) |
|---|---|---|---|---|---|
| A | 8 | **7** | 8 | 1 | 0 / 215 / 352 |
| B | 10 | **7** | 10 | 10 | 399 / 0 / 335 |
| C | 9 | **8** | 9 | 3 | 602 / 364 / 0 |
| **All** | **27** | **22** | **27** | **14** | |

- Excluded automatically: cap_0002, cap_0007 and cap_0028 (`not_quiet`: the desk was already moving in the first 3 ms of the burst).
- Quiet-window noise (median): A 1.9, B 1.8, C 1.8 mV rms.
- Whole-burst peak (median): A 48, B 56, C 66 mV, so A:B:C = 1.00 : 1.17 : 1.38.
- No clipping, no ADC FIFO overflows, no ring overruns.

![Which channel won, per tapped disc (good taps). Left: first arrival (the verdict). Middle: largest amplitude in the first 1 ms after arrival. Right: largest whole-burst peak, normalised per channel.](figures/label_matrix.png)

![Arrival time of each channel relative to the first channel to respond, per tapped disc.](figures/arrival_order.png)

![Typical burst for each tapped disc, -6 to +12 ms around the 45 mV trigger. The tap starts several ms before the trigger fires.](figures/example_bursts.png)

## Analysis
**The wiring is correct.** No block shows a consistent swap. The tapped disc is the most common first arrival in all three blocks, and it has the largest amplitude in the first 1 ms after arrival in **27 of 27** good taps. A wiring mix-up would put whole blocks off the diagonal; instead the misses are scattered.

**Why the first-arrival rule still missed in block B.** The five misses are:

| Capture | Tapped beside | Arrived first | Margin (us) |
|---|---|---|---|
| cap_0003 | A | C | 56 |
| cap_0014 | B | C | 442 |
| cap_0018 | B | C | 88 |
| cap_0020 | B | C | 70 |
| cap_0021 | C | A | 118 |

Four of the five go to **C**, the most sensitive disc. The taps produce a slow ramp, rising over roughly 1-5 ms rather than a sharp click, and the onset threshold is effectively a fixed ~11 mV (6 x a 1.8 mV noise floor) on every channel. On a slow ramp, a disc that responds 1.38x more strongly crosses a fixed threshold sooner. So the onset method is biased towards C. This is a limitation of the simple onset picker, not a wiring fault, and it matters for T004 (arrival order).

**Arrival lags are large.** Discs ~7.5 cm apart respond 200-600 us apart, an apparent speed of roughly 125-375 m/s. That fits slow bending (flexural) waves in the desk rather than fast compression waves. If it holds, the lags are about 100x the 2 us sampling skew, so sample rate is not the limit; onset precision is.

**Taps start well before the trigger.** Onsets fall 0.2-4.9 ms before the 45 mV trigger fires, and three captures were already moving at the very start of the 10 ms pre-trigger window. 10 ms of pre-trigger is marginal for slow taps.

**Whole-burst peak does not measure proximity.** Tapping beside A still gave the largest peak on C (A 44, B 51, C 63 mV), and the normalised version picked the right disc in only 14/27 taps. Over 40 ms the peak is set by the desk ringing as a whole. The **early** amplitude, in the first 1 ms after arrival, does track proximity (27/27).

**Revision to the analysis (same raw data).** The first analysis of this test reported FAIL (first arrival 22/30, normalised peak 14/30). Inspecting the raw captures showed two analysis problems:
- The quiet window ended 2 ms before the trigger, so slow taps contaminated it in 9 captures. The inflated "noise" pushed onset thresholds above the signal.
- The second criterion (whole-burst normalised peak) does not measure proximity, as above.

The quiet window was moved to the first 3 ms of the burst, captures whose quiet window is not quiet are excluded automatically, and the second criterion was dropped before re-analysing. The verdict rule itself (>= 80 % first arrival per block) was not changed. The early-amplitude result is reported for information because it was added after seeing the data.

**Loop dry run.** Capture -> manifest -> observations -> analysis -> clipboard -> workbook worked end to end. Fixed along the way:
- The runner now arms automatically for each block (no keys between taps).
- Re-analysis recomputes every metric from the raw `.npz` files.
- `results.json` now records the analysis code version.

**Limits.** Tap positions judged by eye; one person, one desk, one session; triangle placement approximate (C1).

## Decision & next
- **Labels confirmed: A = pin 31 (GP26), B = pin 32 (GP27), C = pin 34 (GP28).** No rewiring needed.
- Status **partial**: the wiring question is answered, but first arrival with the simple threshold onset is not reliable enough yet (block B 7/10).
- Carry to **T004**: an onset method that is not biased by channel sensitivity, e.g. a per-channel normalised threshold, an AIC picker, or cross-correlation of the early waveform. The C : A sensitivity ratio of 1.38 also points at the tape and mounting.
- Carry to **T002 (burst_capture)**: lengthen the pre-trigger to ~20 ms (post ~30 ms, within the 51 ms ring limit). That is a capture-setting change, so per WORKFLOW §4 it becomes config **C2**. T002 also confirms the noise floor and the shape of the onset.

## Notes (user)
<!-- User's own section. Claude never edits anything here. -->
