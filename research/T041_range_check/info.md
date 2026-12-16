# T041 range_check

- date: 2026-12-05 13:19
- setup: C9
- command: `py tap.py range_check mass_a=46g mass_c=110g drop=1cm tool=light_pen spot=30cm_past_A:5 --discs AC --thr 60 --enter --config C9`
- blocks: mass_a=46g mass_c=110g drop=1cm tool=light_pen spot=30cm_past_A x5
- discs: AC
- capture: 166.7 kS/s per disc, pre 20 ms, post 30 ms, trigger 60 mV, armed by Enter before every tap
- code: files-6cfc98047f | cap-1.4 fs=500000 ring=30000 | 3.4.0; MicroPython v1.29.0 on 2026-08-24 | metrics v2

## Summary (automatic)
- 6 taps, 5 good (metrics v2: <15 kHz, shared onset threshold, discs AC) | excluded: 1 not quiet at the start, 0 no onset, 0 flagged bad
- mass_a=46g mass_c=110g drop=1cm tool=light_pen spot=30cm_past_A: n=5 | first A2 B0 C3 | peak mV 187/5/537 | early mV 28/3/63
- noise (rms, quiet window) mV <15 kHz 1.0/1.0/0.9 | raw 3.7/2.5/2.4  [A/B/C]
