# T053 disc_match_P6

- date: 2026-12-06 00:39
- setup: C9
- command: `py tap.py disc_match_P6 chA=P6 chC=P4 mass=110g tool=pen drop=2cm spot=24cm_past_A:5 chA=P6 chC=P4 mass=110g tool=finger spot=24cm_past_A:5 chA=P6 chC=P4 mass=110g tool=pen drop=2cm spot=24cm_past_C:5 chA=P6 chC=P4 mass=110g tool=finger spot=24cm_past_C:5 --discs AC --thr 60 --enter --config C9`
- blocks: chA=P6 chC=P4 mass=110g tool=pen drop=2cm spot=24cm_past_A x5; chA=P6 chC=P4 mass=110g tool=finger spot=24cm_past_A x5; chA=P6 chC=P4 mass=110g tool=pen drop=2cm spot=24cm_past_C x5; chA=P6 chC=P4 mass=110g tool=finger spot=24cm_past_C x5
- discs: AC
- capture: 166.7 kS/s per disc, pre 20 ms, post 30 ms, trigger 60 mV, armed by Enter before every tap
- code: files-6cfc98047f | cap-1.4 fs=500000 ring=30000 | 3.4.0; MicroPython v1.29.0 on 2026-08-24 | metrics v2

## Summary (automatic)
- 20 taps, 20 good (metrics v2: <15 kHz, shared onset threshold, discs AC)
- chA=P6 chC=P4 mass=110g tool=pen drop=2cm spot=24cm_past_A: n=5 | first A5 B0 C0 | peak mV 1331/73/1411 | early mV 1331/69/1411
- chA=P6 chC=P4 mass=110g tool=finger spot=24cm_past_A: n=5 | first A5 B0 C0 | peak mV 102/24/378 | early mV 19/10/41
- chA=P6 chC=P4 mass=110g tool=pen drop=2cm spot=24cm_past_C: n=5 | first A0 B0 C5 | peak mV 1088/85/1450 | early mV 1088/85/1450
- chA=P6 chC=P4 mass=110g tool=finger spot=24cm_past_C: n=5 | first A0 B0 C5 | peak mV 227/61/1059 | early mV 11/9/68
- noise (rms, quiet window) mV <15 kHz 0.7/2.9/0.7 | raw 2.3/9.5/2.0  [A/B/C]
