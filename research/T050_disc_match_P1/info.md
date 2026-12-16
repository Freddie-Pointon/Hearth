# T050 disc_match_P1

- date: 2026-12-06 00:25
- setup: C9
- command: `py tap.py disc_match_P1 chA=P1 chC=P4 mass=110g tool=pen drop=2cm spot=24cm_past_A:5 chA=P1 chC=P4 mass=110g tool=finger spot=24cm_past_A:5 chA=P1 chC=P4 mass=110g tool=pen drop=2cm spot=24cm_past_C:5 chA=P1 chC=P4 mass=110g tool=finger spot=24cm_past_C:5 --discs AC --thr 60 --enter --config C9`
- blocks: chA=P1 chC=P4 mass=110g tool=pen drop=2cm spot=24cm_past_A x5; chA=P1 chC=P4 mass=110g tool=finger spot=24cm_past_A x5; chA=P1 chC=P4 mass=110g tool=pen drop=2cm spot=24cm_past_C x5; chA=P1 chC=P4 mass=110g tool=finger spot=24cm_past_C x5
- discs: AC
- capture: 166.7 kS/s per disc, pre 20 ms, post 30 ms, trigger 60 mV, armed by Enter before every tap
- code: files-6cfc98047f | cap-1.4 fs=500000 ring=30000 | 3.4.0; MicroPython v1.29.0 on 2026-08-24 | metrics v2

## Summary (automatic)
- 3 taps, 3 good (metrics v2: <15 kHz, shared onset threshold, discs AC)
- chA=P1 chC=P4 mass=110g tool=pen drop=2cm spot=24cm_past_A: n=3 | first A3 B0 C0 | peak mV 486/23/18 | early mV 98/10/13
- noise (rms, quiet window) mV <15 kHz 1.1/3.0/1.5 | raw 2.4/10.7/2.4  [A/B/C]
