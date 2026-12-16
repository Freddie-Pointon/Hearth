# T028 abc_check

- date: 2026-12-03 14:41
- setup: C?
- command: `py tap.py abc_check near=centre tool=pen:10 near=A tool=pen:5 near=B tool=pen:5 near=C tool=pen:5 --discs ABC --thr 40`
- blocks: near=centre tool=pen x10; near=A tool=pen x5; near=B tool=pen x5; near=C tool=pen x5
- discs: ABC
- capture: 166.7 kS/s per disc, pre 20 ms, post 30 ms, trigger 40 mV
- code: files-b004dcb0fc | cap-1.4 fs=500000 ring=30000 | 3.4.0; MicroPython v1.29.0 on 2026-08-24 | metrics v2

## Summary (automatic)
- 25 taps, 25 good (metrics v2: <15 kHz, shared onset threshold, discs ABC)
- near=centre tool=pen: n=10 | first A0 B10 C0 | peak mV 857/980/663 | early mV 857/980/663
- near=A tool=pen: n=5 | first A5 B0 C0 | peak mV 708/510/485 | early mV 708/510/485
- near=B tool=pen: n=5 | first A1 B0 C4 | peak mV 490/507/522 | early mV 490/507/522
- near=C tool=pen: n=5 | first A0 B5 C0 | peak mV 475/514/304 | early mV 475/514/304
- noise (rms, quiet window) mV <15 kHz 0.8/1.4/0.7 | raw 2.2/6.4/1.9  [A/B/C]
