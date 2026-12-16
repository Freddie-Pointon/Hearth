---
id: T010
title: Fast-rise trigger (cap-1.3) - Pico too slow
date: 2026-11-17
config: C6
status: fail
headline: All 20 events flagged ring_overrun - at 125 MHz the Pico could not run the fast-rise filter in real time, so every event's data is invalid
---

## Aim
Test the cap-1.3 fast-rise trigger (15 mV, 3 samples in a row) on the same double taps as T009.

## Setup
Config C6. Firmware cap-1.3 at the default 125 MHz CPU clock; Pico heap free 147 KB. Data: `C:\IoT\research\T010_double_tap\`.

## Procedure
Double taps beyond W (block 1). The block never completed because flagged events don't count; the last few were tapped directly on disc W. Stopped after 20 events.

## Physical observations
User: the program never moved on to the beyond-B block, and taps directly on W still did not record both taps.

## Results
- 20/20 events: ring_overrun = 1 (no FIFO overflows).
- Symptoms of invalid data: tap 2 "found" at exactly 100 ms (start of the window) in many events, "ringing never died" in all.

## Analysis
After tap 1 the Pico must process each 1 ms block before the 60 ms ring overwrites it (overrun beyond 51 ms behind). The per-sample filter (which also switched channel every sample) took longer than real time, so the processing fell behind and read overwritten data. In simulation this did not show because CPU speed isn't modelled.

## Decision & next
cap-1.4 (written, not yet run): filter loop restructured to one disc at a time (stride 3, no per-sample channel switching), CPU at 200 MHz during double-tap capture only (ADC clock unaffected), and each event reports the maximum processing lag ("Pico lag max X of 51 ms"). Re-run the same test.

## Notes (user)
<!-- User's own section. Claude never edits anything here. -->
