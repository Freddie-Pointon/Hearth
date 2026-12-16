# T024 ab_check

- date: 2026-12-03 14:11
- setup: C?
- command: `py tap.py ab_check near=A tool=pen:5 near=B tool=pen:5 near=mid tool=pen:5 --discs AB --thr 40`
- blocks: near=A tool=pen x5; near=B tool=pen x5; near=mid tool=pen x5
- discs: AB
- capture: 166.7 kS/s per disc, pre 20 ms, post 30 ms, trigger 40 mV
- code: files-b004dcb0fc | cap-1.4 fs=500000 ring=30000 | 3.4.0; MicroPython v1.29.0 on 2026-08-24 | metrics v2

## Summary (automatic)
- 15 taps, 15 good (metrics v2: <15 kHz, shared onset threshold, discs AB)
- near=A tool=pen: n=5 | first A5 B0 C0 | peak mV 750/788/3 | early mV 750/696/2
- near=B tool=pen: n=5 | first A0 B5 C0 | peak mV 702/759/3 | early mV 702/621/2
- near=mid tool=pen: n=5 | first A4 B1 C0 | peak mV 1370/901/6 | early mV 1370/901/6
- noise (rms, quiet window) mV <15 kHz 0.8/1.2/0.5 | raw 3.0/6.4/1.7  [A/B/C]
