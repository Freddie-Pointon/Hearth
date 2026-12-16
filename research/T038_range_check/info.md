# T038 range_check

- date: 2026-12-05 13:09
- setup: C9
- command: `py tap.py range_check mass_a=46g mass_c=110g drop=1cm:5 --discs AC --thr 60 --enter --config C9`
- blocks: mass_a=46g mass_c=110g drop=1cm x5
- discs: AC
- capture: 166.7 kS/s per disc, pre 20 ms, post 30 ms, trigger 60 mV, armed by Enter before every tap
- code: files-6cfc98047f | cap-1.4 fs=500000 ring=30000 | 3.4.0; MicroPython v1.29.0 on 2026-08-24 | metrics v2

## Summary (automatic)
- 7 taps, 5 good (metrics v2: <15 kHz, shared onset threshold, discs AC) | excluded: 0 not quiet at the start, 2 no onset, 0 flagged bad
- mass_a=46g mass_c=110g drop=1cm: n=5 | first A4 B0 C1 | peak mV 1694/5/1329 | early mV 1694/3/1329
- noise (rms, quiet window) mV <15 kHz 1.0/1.0/1.0 | raw 3.8/2.5/2.4  [A/B/C]
