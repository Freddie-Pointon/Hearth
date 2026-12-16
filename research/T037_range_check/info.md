# T037 range_check

- date: 2026-12-05 13:05
- setup: C9
- command: `py tap.py range_check mass_a=46g mass_c=110g drop=3cm:5 --discs AC --thr 60 --enter --config C9`
- blocks: mass_a=46g mass_c=110g drop=3cm x5
- discs: AC
- capture: 166.7 kS/s per disc, pre 20 ms, post 30 ms, trigger 60 mV, armed by Enter before every tap
- code: files-6cfc98047f | cap-1.4 fs=500000 ring=30000 | 3.4.0; MicroPython v1.29.0 on 2026-08-24 | metrics v2

## Summary (automatic)
- 6 taps, 4 good (metrics v2: <15 kHz, shared onset threshold, discs AC) | excluded: 1 not quiet at the start, 1 no onset, 0 flagged bad
- mass_a=46g mass_c=110g drop=3cm: n=4 | first A3 B0 C1 | peak mV 1658/5/1659 | early mV 631/3/661
- noise (rms, quiet window) mV <15 kHz 2.5/1.0/2.0 | raw 4.5/2.5/3.0  [A/B/C]
