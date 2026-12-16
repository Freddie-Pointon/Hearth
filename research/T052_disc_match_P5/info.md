# T052 disc_match_P5

- date: 2026-12-06 00:35
- setup: C9
- command: `py tap.py disc_match_P5 chA=P5 chC=P4 mass=110g tool=pen drop=2cm spot=24cm_past_A:5 chA=P5 chC=P4 mass=110g tool=finger spot=24cm_past_A:5 chA=P5 chC=P4 mass=110g tool=pen drop=2cm spot=24cm_past_C:5 chA=P5 chC=P4 mass=110g tool=finger spot=24cm_past_C:5 --discs AC --thr 60 --enter --config C9`
- blocks: chA=P5 chC=P4 mass=110g tool=pen drop=2cm spot=24cm_past_A x5; chA=P5 chC=P4 mass=110g tool=finger spot=24cm_past_A x5; chA=P5 chC=P4 mass=110g tool=pen drop=2cm spot=24cm_past_C x5; chA=P5 chC=P4 mass=110g tool=finger spot=24cm_past_C x5
- discs: AC
- capture: 166.7 kS/s per disc, pre 20 ms, post 30 ms, trigger 60 mV, armed by Enter before every tap
- code: files-6cfc98047f | cap-1.4 fs=500000 ring=30000 | 3.4.0; MicroPython v1.29.0 on 2026-08-24 | metrics v2

## Summary (automatic)
- 20 taps, 20 good (metrics v2: <15 kHz, shared onset threshold, discs AC)
- chA=P5 chC=P4 mass=110g tool=pen drop=2cm spot=24cm_past_A: n=5 | first A5 B0 C0 | peak mV 679/89/1510 | early mV 679/76/1503
- chA=P5 chC=P4 mass=110g tool=finger spot=24cm_past_A: n=5 | first A3 B0 C2 | peak mV 514/24/196 | early mV 112/12/12
- chA=P5 chC=P4 mass=110g tool=pen drop=2cm spot=24cm_past_C: n=5 | first A4 B0 C1 | peak mV 516/26/10 | early mV 112/11/4
- chA=P5 chC=P4 mass=110g tool=finger spot=24cm_past_C: n=5 | first A0 B0 C5 | peak mV 165/29/265 | early mV 11/13/30
- noise (rms, quiet window) mV <15 kHz 1.2/3.1/0.8 | raw 2.4/10.4/2.0  [A/B/C]
