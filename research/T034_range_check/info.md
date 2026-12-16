# T034 range_check

- date: 2026-12-05 12:57
- setup: C9
- command: `py tap.py range_check mass_a=46g mass_c=110g spot=10cm_past_A drop=5cm tool=pen:5 --discs AC --thr 60 --config C9`
- blocks: mass_a=46g mass_c=110g spot=10cm_past_A drop=5cm tool=pen x5
- discs: AC
- capture: 166.7 kS/s per disc, pre 20 ms, post 30 ms, trigger 60 mV
- code: files-e38533a183 | cap-1.4 fs=500000 ring=30000 | 3.4.0; MicroPython v1.29.0 on 2026-08-24 | metrics v2

## Summary (automatic)
- 7 taps, 5 good (metrics v2: <15 kHz, shared onset threshold, discs AC) | excluded: 2 not quiet at the start, 0 no onset, 0 flagged bad
- mass_a=46g mass_c=110g spot=10cm_past_A drop=5cm tool=pen: n=5 | first A2 B0 C3 | peak mV 845/75/1661 | early mV 8/4/72
- noise (rms, quiet window) mV <15 kHz 0.9/1.0/1.7 | raw 2.1/2.5/2.8  [A/B/C]
