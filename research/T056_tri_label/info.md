# T056 tri_label

- date: 2026-12-06 14:58
- setup: C11
- command: `py tap.py tri_label near=A tool=pen drop=2cm side=10:5 near=B tool=pen drop=2cm side=10:5 near=C tool=pen drop=2cm side=10:5 --thr 60 --enter --config C11`
- blocks: near=A tool=pen drop=2cm side=10 x5; near=B tool=pen drop=2cm side=10 x5; near=C tool=pen drop=2cm side=10 x5
- discs: ABC
- capture: 166.7 kS/s per disc, pre 20 ms, post 30 ms, trigger 60 mV, armed by Enter before every tap
- code: files-0ba7248f17 | cap-1.4 fs=500000 ring=30000 | 3.4.0; MicroPython v1.29.0 on 2026-08-24 | metrics v2

## Summary (automatic)
- 16 taps, 15 good (metrics v2: <15 kHz, shared onset threshold, discs ABC) | excluded: 1 not quiet at the start, 0 no onset, 0 flagged bad
- near=A tool=pen drop=2cm side=10: n=5 | first A5 B0 C0 | peak mV 1731/849/1656 | early mV 1731/621/1064
- near=B tool=pen drop=2cm side=10: n=5 | first A0 B2 C3 | peak mV 1374/1707/1689 | early mV 848/1707/747
- near=C tool=pen drop=2cm side=10: n=5 | first A0 B0 C5 | peak mV 1720/1202/1732 | early mV 1720/1202/1732
- noise (rms, quiet window) mV <15 kHz 0.7/0.9/0.7 | raw 2.4/2.3/1.9  [A/B/C]
