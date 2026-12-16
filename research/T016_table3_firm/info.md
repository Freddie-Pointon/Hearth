# T016 table3_firm

- date: 2026-11-18 23:43
- setup: C8
- command: `py tap.py table3_firm pos=beyondA strength=firm:10 pos=beyondB strength=firm:10 pos=middle strength=firm:10 --discs AB --config C8`
- blocks: pos=beyondA strength=firm x10; pos=beyondB strength=firm x10; pos=middle strength=firm x10
- discs: AB
- capture: 166.7 kS/s per disc, pre 20 ms, post 30 ms, trigger 30 mV
- code: files-efdb6fc268 | cap-1.4 fs=500000 ring=30000 | 3.4.0; MicroPython v1.29.0 on 2026-08-24 | metrics v2

## Summary (automatic)
- 30 taps, 30 good (metrics v2: <15 kHz, shared onset threshold, discs AB)
- pos=beyondA strength=firm: n=10 | first A1 B9 C0 | peak mV 51/63/3 | early mV 27/34/1
- pos=beyondB strength=firm: n=10 | first A0 B10 C0 | peak mV 45/69/3 | early mV 14/37/2
- pos=middle strength=firm: n=10 | first A1 B9 C0 | peak mV 62/94/3 | early mV 16/37/1
- noise (rms, quiet window) mV <15 kHz 0.8/1.5/0.6 | raw 2.3/6.1/1.8  [A/B/C]
