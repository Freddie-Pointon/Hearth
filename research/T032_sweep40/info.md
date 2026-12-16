# T032 sweep40

- date: 2026-12-03 15:08
- setup: C?
- command: `py tap.py sweep40 --sweep 40 --dist 15 --taps 5 --thr 40`
- blocks: angle=0 dist=15 tool=pen x5; angle=40 dist=15 tool=pen x5; angle=80 dist=15 tool=pen x5; angle=120 dist=15 tool=pen x5; angle=160 dist=15 tool=pen x5; angle=200 dist=15 tool=pen x5; angle=240 dist=15 tool=pen x5; angle=280 dist=15 tool=pen x5; angle=320 dist=15 tool=pen x5
- discs: ABC
- capture: 166.7 kS/s per disc, pre 20 ms, post 30 ms, trigger 40 mV
- code: files-14e51ab40f | cap-1.4 fs=500000 ring=30000 | 3.4.0; MicroPython v1.29.0 on 2026-08-24 | metrics v2

## Summary (automatic)
- 45 taps, 45 good (metrics v2: <15 kHz, shared onset threshold, discs ABC)
- angle=0 dist=15 tool=pen: n=5 | first A5 B0 C0 | peak mV 504/724/459 | early mV 504/724/459
- angle=40 dist=15 tool=pen: n=5 | first A5 B0 C0 | peak mV 704/916/653 | early mV 704/916/653
- angle=80 dist=15 tool=pen: n=5 | first A0 B5 C0 | peak mV 345/734/392 | early mV 345/734/392
- angle=120 dist=15 tool=pen: n=5 | first A0 B5 C0 | peak mV 324/929/396 | early mV 324/929/396
- angle=160 dist=15 tool=pen: n=5 | first A0 B5 C0 | peak mV 250/1054/250 | early mV 250/1054/250
- angle=200 dist=15 tool=pen: n=5 | first A0 B3 C2 | peak mV 117/263/104 | early mV 102/263/93
- angle=240 dist=15 tool=pen: n=5 | first A0 B0 C5 | peak mV 239/450/205 | early mV 239/450/202
- angle=280 dist=15 tool=pen: n=5 | first A0 B0 C5 | peak mV 296/695/305 | early mV 296/695/305
- angle=320 dist=15 tool=pen: n=5 | first A0 B0 C5 | peak mV 214/766/317 | early mV 204/766/317
- noise (rms, quiet window) mV <15 kHz 0.8/1.5/0.7 | raw 2.2/6.3/1.9  [A/B/C]
