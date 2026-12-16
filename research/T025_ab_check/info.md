# T025 ab_check

- date: 2026-12-03 14:12
- setup: C?
- command: `py tap.py ab_check near=A tool=pen:5 near=B tool=pen:5 near=mid tool=pen:5 --discs AB --thr 40`
- blocks: near=A tool=pen x5; near=B tool=pen x5; near=mid tool=pen x5
- discs: AB
- capture: 166.7 kS/s per disc, pre 20 ms, post 30 ms, trigger 40 mV
- code: files-b004dcb0fc | cap-1.4 fs=500000 ring=30000 | 3.4.0; MicroPython v1.29.0 on 2026-08-24 | metrics v2

## Summary (automatic)
- 15 taps, 15 good (metrics v2: <15 kHz, shared onset threshold, discs AB)
- near=A tool=pen: n=5 | first A3 B2 C0 | peak mV 137/194/3 | early mV 61/32/1
- near=B tool=pen: n=5 | first A1 B4 C0 | peak mV 199/667/2 | early mV 186/309/1
- near=mid tool=pen: n=5 | first A3 B2 C0 | peak mV 489/558/3 | early mV 356/558/2
- noise (rms, quiet window) mV <15 kHz 0.9/1.3/0.5 | raw 3.0/6.4/1.7  [A/B/C]
