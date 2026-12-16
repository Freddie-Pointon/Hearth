---
id: T009
title: Double tap with 100-400 ms window (cap-1.2)
date: 2026-11-17
config: C6
status: partial
headline: Beyond B 5/5 detected (gaps 297-312 ms), no false doubles; beyond W only 1/5 - second taps there were 28 mV or below ~19 mV, under the 30 mV trigger
---

## Aim
Re-run T008 with the cap-1.2 rule: tap 2 counted from 100 to 400 ms after tap 1; "ringing died" reported only.

## Setup
Config C6. Firmware cap-1.2, otherwise as T008 (30 mV raw trigger, envelope 450 ms). Data: `C:\IoT\research\T009_double_tap\`.

## Procedure
5 double taps beyond W, 5 beyond B. The user confirmed every event was a real double tap.

## Physical observations
None recorded.

## Results
| Spot | Detected | Gaps (ms) | Notes |
|---|---|---|---|
| beyondB | 5/5 | 297, 301, 309, 312, 312 | |
| beyondW | 1/5 | 318 | missed: one tap 2 at ~293 ms only 28 mV; three not visible (<= 19 mV) within 450 ms |

Tap-1 peaks beyond W: 31-39 mV (trigger 30 mV). No false doubles in any of the 10 events. Most tap-1 snapshots flagged not_quiet (desk already moving 10 ms before).

## Analysis
The window rule works; the user's spacing this run (297-318 ms) was slower than in T008 (205-275 ms), so 400 ms was needed. The failures at beyond W are signal size: that spot is 15 cm past the weak disc W and ~22 cm from B, so taps barely clear the trigger, and the trigger cannot be lowered while the wobble reaches 24-27 mV.

## Decision & next
cap-1.3: trigger on fast rises (sample minus mean of the previous 2 ms) at 15 mV, 3 samples in a row (to reject the ADC's single-sample spikes). More op-amp gain would help weak taps against ADC noise but scales the wobble too, so it is not the fix for this (T010).

## Notes (user)
<!-- User's own section. Claude never edits anything here. -->
