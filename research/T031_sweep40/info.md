# T031 sweep40

- date: 2026-12-03 15:07
- setup: C?
- command: `py tap.py sweep40 --sweep 40 --dist 15 --taps 5 --thr 40`
- blocks: angle=0 dist=15 tool=pen x5; angle=40 dist=15 tool=pen x5; angle=80 dist=15 tool=pen x5; angle=120 dist=15 tool=pen x5; angle=160 dist=15 tool=pen x5; angle=200 dist=15 tool=pen x5; angle=240 dist=15 tool=pen x5; angle=280 dist=15 tool=pen x5; angle=320 dist=15 tool=pen x5
- discs: ABC
- capture: 166.7 kS/s per disc, pre 20 ms, post 30 ms, trigger 40 mV
- code: files-14e51ab40f | cap-1.4 fs=500000 ring=30000 | 3.4.0; MicroPython v1.29.0 on 2026-08-24 | metrics v2

## Summary (automatic)
- 6 taps, 6 good (metrics v2: <15 kHz, shared onset threshold, discs ABC)
- angle=0 dist=15 tool=pen: n=5 | first A2 B3 C0 | peak mV 318/755/406 | early mV 318/755/406
- angle=40 dist=15 tool=pen: n=1 | first A1 B0 C0 | peak mV 102/111/70 | early mV 88/110/63
- noise (rms, quiet window) mV <15 kHz 0.8/1.4/0.7 | raw 2.2/6.3/1.9  [A/B/C]
