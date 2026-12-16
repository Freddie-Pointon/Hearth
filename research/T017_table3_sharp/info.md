# T017 table3_sharp

- date: 2026-11-18 23:51
- setup: C8
- command: `py tap.py table3_sharp pos=beyondA strength=nail:5 pos=beyondB strength=nail:5 pos=middle strength=nail:5 --discs AB --config C8`
- blocks: pos=beyondA strength=nail x5; pos=beyondB strength=nail x5; pos=middle strength=nail x5
- discs: AB
- capture: 166.7 kS/s per disc, pre 20 ms, post 30 ms, trigger 30 mV
- code: files-efdb6fc268 | cap-1.4 fs=500000 ring=30000 | 3.4.0; MicroPython v1.29.0 on 2026-08-24 | metrics v2

## Summary (automatic)
- 15 taps, 15 good (metrics v2: <15 kHz, shared onset threshold, discs AB)
- pos=beyondA strength=nail: n=5 | first A5 B0 C0 | peak mV 391/542/3 | early mV 391/453/2
- pos=beyondB strength=nail: n=5 | first A0 B5 C0 | peak mV 217/429/3 | early mV 217/429/2
- pos=middle strength=nail: n=5 | first A3 B2 C0 | peak mV 310/714/3 | early mV 310/714/3
- noise (rms, quiet window) mV <15 kHz 0.8/1.4/0.6 | raw 2.3/6.0/1.8  [A/B/C]
