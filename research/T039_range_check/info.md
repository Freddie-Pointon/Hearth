# T039 range_check

- date: 2026-12-05 13:10
- setup: C9
- command: `py tap.py range_check mass_a=46g mass_c=110g drop=1cm:5 --discs AC --thr 60 --enter --config C9`
- blocks: mass_a=46g mass_c=110g drop=1cm x5
- discs: AC
- capture: 166.7 kS/s per disc, pre 20 ms, post 30 ms, trigger 60 mV, armed by Enter before every tap
- code: files-6cfc98047f | cap-1.4 fs=500000 ring=30000 | 3.4.0; MicroPython v1.29.0 on 2026-08-24 | metrics v2

## Summary (automatic)
- 5 taps, 5 good (metrics v2: <15 kHz, shared onset threshold, discs AC)
- mass_a=46g mass_c=110g drop=1cm: n=5 | first A5 B0 C0 | peak mV 1475/5/1303 | early mV 1386/3/1303
- noise (rms, quiet window) mV <15 kHz 1.1/1.0/0.9 | raw 3.8/2.6/2.3  [A/B/C]
