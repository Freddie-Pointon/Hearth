# T057 tri_label_B

- date: 2026-12-06 15:01
- setup: C11
- command: `py tap.py tri_label_B near=B tool=pen drop=2cm side=10:5 --thr 60 --enter --config C11`
- blocks: near=B tool=pen drop=2cm side=10 x5
- discs: ABC
- capture: 166.7 kS/s per disc, pre 20 ms, post 30 ms, trigger 60 mV, armed by Enter before every tap
- code: files-0ba7248f17 | cap-1.4 fs=500000 ring=30000 | 3.4.0; MicroPython v1.29.0 on 2026-08-24 | metrics v2

## Summary (automatic)
- 5 taps, 5 good (metrics v2: <15 kHz, shared onset threshold, discs ABC)
- near=B tool=pen drop=2cm side=10: n=5 | first A0 B5 C0 | peak mV 1577/1775/1695 | early mV 1577/1775/1695
- noise (rms, quiet window) mV <15 kHz 0.8/0.9/0.7 | raw 2.3/2.4/1.8  [A/B/C]
