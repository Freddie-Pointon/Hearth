# T027 abc_check

- date: 2026-12-03 14:35
- setup: C?
- command: `py tap.py abc_check near=centre tool=pen:10 near=A tool=pen:5 near=B tool=pen:5 near=C tool=pen:5 --discs ABC --thr 40`
- blocks: near=centre tool=pen x10; near=A tool=pen x5; near=B tool=pen x5; near=C tool=pen x5
- discs: ABC
- capture: 166.7 kS/s per disc, pre 20 ms, post 30 ms, trigger 40 mV
- code: files-b004dcb0fc | cap-1.4 fs=500000 ring=30000 | 3.4.0; MicroPython v1.29.0 on 2026-08-24 | metrics v2

## Summary (automatic)
- 25 taps, 25 good (metrics v2: <15 kHz, shared onset threshold, discs ABC)
- near=centre tool=pen: n=10 | first A0 B1 C9 | peak mV 595/669/413 | early mV 595/669/413
- near=A tool=pen: n=5 | first A5 B0 C0 | peak mV 671/516/333 | early mV 671/503/333
- near=B tool=pen: n=5 | first A0 B5 C0 | peak mV 405/766/386 | early mV 405/766/385
- near=C tool=pen: n=5 | first A0 B0 C5 | peak mV 310/220/245 | early mV 310/220/245
- noise (rms, quiet window) mV <15 kHz 0.8/1.5/0.8 | raw 2.2/6.2/2.4  [A/B/C]
