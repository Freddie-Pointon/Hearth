# T014 table3_two_disc

- date: 2026-11-18 23:24
- setup: C8
- command: `py tap.py table3_two_disc pos=beyondA strength=firm:10 pos=beyondB strength=firm:10 pos=middle strength=firm:10 --config C8`
- blocks: pos=beyondA strength=firm x10; pos=beyondB strength=firm x10; pos=middle strength=firm x10
- capture: 166.7 kS/s per disc, pre 20 ms, post 30 ms, trigger 30 mV
- code: files-8e5e46a84d | cap-1.4 fs=500000 ring=30000 | 3.4.0; MicroPython v1.29.0 on 2026-08-24
- discs: AB

## Summary (automatic)
- 30 taps, 30 good (metrics v2: <15 kHz, shared onset threshold, discs AB)
- pos=beyondA strength=firm: n=10 | first A10 B0 C0 | peak mV 31/9/3 | early mV 20/6/1
- pos=beyondB strength=firm: n=10 | first A10 B0 C0 | peak mV 33/9/3 | early mV 19/8/2
- pos=middle strength=firm: n=10 | first A9 B1 C0 | peak mV 32/16/3 | early mV 19/15/2
- noise (rms, quiet window) mV <15 kHz 0.8/0.9/0.6 | raw 2.2/2.6/1.8  [A/B/C]
