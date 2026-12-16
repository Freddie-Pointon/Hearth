# T029 abc_remount

- date: 2026-12-03 14:51
- setup: C?
- command: `py tap.py abc_remount near=centre swap=BC mount=new_tape tool=pen:10 near=A swap=BC mount=new_tape tool=pen:5 near=B swap=BC mount=new_tape tool=pen:5 near=C swap=BC mount=new_tape tool=pen:5 --discs ABC --thr 40`
- blocks: near=centre swap=BC mount=new_tape tool=pen x10; near=A swap=BC mount=new_tape tool=pen x5; near=B swap=BC mount=new_tape tool=pen x5; near=C swap=BC mount=new_tape tool=pen x5
- discs: ABC
- capture: 166.7 kS/s per disc, pre 20 ms, post 30 ms, trigger 40 mV
- code: files-b004dcb0fc | cap-1.4 fs=500000 ring=30000 | 3.4.0; MicroPython v1.29.0 on 2026-08-24 | metrics v2

## Summary (automatic)
- 25 taps, 25 good (metrics v2: <15 kHz, shared onset threshold, discs ABC)
- near=centre swap=BC mount=new_tape tool=pen: n=10 | first A1 B9 C0 | peak mV 313/902/1041 | early mV 313/902/1041
- near=A swap=BC mount=new_tape tool=pen: n=5 | first A5 B0 C0 | peak mV 403/578/401 | early mV 403/578/401
- near=B swap=BC mount=new_tape tool=pen: n=5 | first A1 B0 C4 | peak mV 363/573/884 | early mV 363/573/884
- near=C swap=BC mount=new_tape tool=pen: n=5 | first A0 B5 C0 | peak mV 299/508/347 | early mV 299/508/347
- noise (rms, quiet window) mV <15 kHz 0.8/1.4/0.7 | raw 2.2/6.2/2.0  [A/B/C]
