# T019 table3_sharp_lownoise

- date: 2026-11-19 00:17
- setup: C9
- command: `py tap.py table3_sharp_lownoise pos=beyondA strength=pen:5 pos=beyondB strength=pen:5 pos=middle strength=pen:5 --discs AB --config C9`
- blocks: pos=beyondA strength=pen x5; pos=beyondB strength=pen x5; pos=middle strength=pen x5
- discs: AB
- capture: 166.7 kS/s per disc, pre 20 ms, post 30 ms, trigger 30 mV
- code: files-b004dcb0fc | cap-1.4 fs=500000 ring=30000 | 3.4.0; MicroPython v1.29.0 on 2026-08-24 | metrics v2

## Summary (automatic)
- 15 taps, 15 good (metrics v2: <15 kHz, shared onset threshold, discs AB)
- pos=beyondA strength=pen: n=5 | first A5 B0 C0 | peak mV 355/69/3 | early mV 355/69/2
- pos=beyondB strength=pen: n=5 | first A0 B5 C0 | peak mV 171/84/3 | early mV 171/84/2
- pos=middle strength=pen: n=5 | first A3 B2 C0 | peak mV 356/242/3 | early mV 356/242/2
- noise (rms, quiet window) mV <15 kHz 0.8/0.8/0.6 | raw 2.3/1.8/1.9  [A/B/C]
