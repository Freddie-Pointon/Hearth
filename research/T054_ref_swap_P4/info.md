# T054 ref_swap_P4

- date: 2026-12-06 00:54
- setup: C9
- command: `py tap.py ref_swap_P4 chA=P4 chC=P6 mass=110g tool=pen drop=2cm spot=24cm_past_A:5 chA=P4 chC=P6 mass=110g tool=finger spot=24cm_past_A:5 chA=P4 chC=P6 mass=110g tool=pen drop=2cm spot=24cm_past_C:5 chA=P4 chC=P6 mass=110g tool=finger spot=24cm_past_C:5 --discs AC --thr 60 --enter --config C9`
- blocks: chA=P4 chC=P6 mass=110g tool=pen drop=2cm spot=24cm_past_A x5; chA=P4 chC=P6 mass=110g tool=finger spot=24cm_past_A x5; chA=P4 chC=P6 mass=110g tool=pen drop=2cm spot=24cm_past_C x5; chA=P4 chC=P6 mass=110g tool=finger spot=24cm_past_C x5
- discs: AC
- capture: 166.7 kS/s per disc, pre 20 ms, post 30 ms, trigger 60 mV, armed by Enter before every tap
- code: files-6cfc98047f | cap-1.4 fs=500000 ring=30000 | 3.4.0; MicroPython v1.29.0 on 2026-08-24 | metrics v2

## Summary (automatic)
- 20 taps, 20 good (metrics v2: <15 kHz, shared onset threshold, discs AC)
- chA=P4 chC=P6 mass=110g tool=pen drop=2cm spot=24cm_past_A: n=5 | first A5 B0 C0 | peak mV 1680/5/1000 | early mV 1680/3/1000
- chA=P4 chC=P6 mass=110g tool=finger spot=24cm_past_A: n=5 | first A5 B0 C0 | peak mV 806/4/367 | early mV 60/3/18
- chA=P4 chC=P6 mass=110g tool=pen drop=2cm spot=24cm_past_C: n=5 | first A0 B0 C5 | peak mV 1663/5/1266 | early mV 1659/3/1266
- chA=P4 chC=P6 mass=110g tool=finger spot=24cm_past_C: n=5 | first A5 B0 C0 | peak mV 1646/5/1084 | early mV 16/3/35
- noise (rms, quiet window) mV <15 kHz 0.8/1.0/0.7 | raw 2.3/2.5/2.0  [A/B/C]
