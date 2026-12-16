# T015 table3_two_disc

- date: 2026-11-18 23:30
- setup: C8
- command: `py tap.py table3_two_disc pos=beyondA strength=light:10 pos=beyondB strength=light:10 pos=middle strength=light:10 --config C8`
- blocks: pos=beyondA strength=light x10; pos=beyondB strength=light x10; pos=middle strength=light x10
- capture: 166.7 kS/s per disc, pre 20 ms, post 30 ms, trigger 30 mV
- code: files-8e5e46a84d | cap-1.4 fs=500000 ring=30000 | 3.4.0; MicroPython v1.29.0 on 2026-08-24
- discs: AB

## Summary (automatic)
- 51 taps, 51 good (metrics v2: <15 kHz, shared onset threshold, discs AB)
- pos=beyondA strength=light: n=51 | first A23 B28 C0 | peak mV 50/47/3 | early mV 28/34/1
- noise (rms, quiet window) mV <15 kHz 0.8/1.2/0.6 | raw 2.3/5.8/1.8  [A/B/C]
