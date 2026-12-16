# T030 abc_remount

- date: 2026-12-03 14:55
- setup: C?
- command: `py tap.py abc_remount near=centre swap=BC mount=new_tape tool=pen:10 near=A swap=BC mount=new_tape tool=pen:5 near=B swap=BC mount=new_tape tool=pen:5 near=C swap=BC mount=new_tape tool=pen:5 --discs ABC --thr 40`
- blocks: near=centre swap=BC mount=new_tape tool=pen x10; near=A swap=BC mount=new_tape tool=pen x5; near=B swap=BC mount=new_tape tool=pen x5; near=C swap=BC mount=new_tape tool=pen x5
- discs: ABC
- capture: 166.7 kS/s per disc, pre 20 ms, post 30 ms, trigger 40 mV
- code: files-b004dcb0fc | cap-1.4 fs=500000 ring=30000 | 3.4.0; MicroPython v1.29.0 on 2026-08-24 | metrics v2

## Summary (automatic)
- 25 taps, 25 good (metrics v2: <15 kHz, shared onset threshold, discs ABC)
- near=centre swap=BC mount=new_tape tool=pen: n=10 | first A3 B2 C5 | peak mV 229/300/204 | early mV 222/300/204
- near=A swap=BC mount=new_tape tool=pen: n=5 | first A2 B0 C3 | peak mV 153/301/285 | early mV 153/301/285
- near=B swap=BC mount=new_tape tool=pen: n=5 | first A2 B0 C3 | peak mV 188/733/312 | early mV 188/733/312
- near=C swap=BC mount=new_tape tool=pen: n=5 | first A2 B2 C1 | peak mV 232/186/189 | early mV 232/186/189
- noise (rms, quiet window) mV <15 kHz 0.8/1.4/0.8 | raw 2.3/6.3/2.1  [A/B/C]
