# T049 disc_match_P3

- date: 2026-12-06 00:16
- setup: C9
- command: `py tap.py disc_match_P3 chA=P3 chC=P4 mass=110g tool=pen drop=5cm spot=24cm_past_A:5 chA=P3 chC=P4 mass=110g tool=finger spot=24cm_past_A:5 chA=P3 chC=P4 mass=110g tool=pen drop=5cm spot=24cm_past_C:5 chA=P3 chC=P4 mass=110g tool=finger spot=24cm_past_C:5 --discs AC --thr 60 --enter --config C9`
- blocks: chA=P3 chC=P4 mass=110g tool=pen drop=5cm spot=24cm_past_A x5; chA=P3 chC=P4 mass=110g tool=finger spot=24cm_past_A x5; chA=P3 chC=P4 mass=110g tool=pen drop=5cm spot=24cm_past_C x5; chA=P3 chC=P4 mass=110g tool=finger spot=24cm_past_C x5
- discs: AC
- capture: 166.7 kS/s per disc, pre 20 ms, post 30 ms, trigger 60 mV, armed by Enter before every tap
- code: files-6cfc98047f | cap-1.4 fs=500000 ring=30000 | 3.4.0; MicroPython v1.29.0 on 2026-08-24 | metrics v2

## Summary (automatic)
- 25 taps, 20 good (metrics v2: <15 kHz, shared onset threshold, discs AC) | excluded: 0 not quiet at the start, 5 no onset, 0 flagged bad
- chA=P3 chC=P4 mass=110g tool=pen drop=5cm spot=24cm_past_A: n=5 | first A4 B0 C1 | peak mV 1141/4/1544 | early mV 1141/3/1544
- chA=P3 chC=P4 mass=110g tool=finger spot=24cm_past_A: n=5 | first A0 B0 C5 | peak mV 505/4/433 | early mV 16/3/54
- chA=P3 chC=P4 mass=110g tool=pen drop=5cm spot=24cm_past_C: n=5 | first A0 B0 C5 | peak mV 986/4/1683 | early mV 986/3/1683
- chA=P3 chC=P4 mass=110g tool=finger spot=24cm_past_C: n=5 | first A0 B0 C5 | peak mV 993/7/1651 | early mV 8/2/147
- noise (rms, quiet window) mV <15 kHz 1.0/1.0/0.8 | raw 2.6/2.4/2.1  [A/B/C]
