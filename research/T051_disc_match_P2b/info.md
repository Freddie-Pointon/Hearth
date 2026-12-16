# T051 disc_match_P2b

- date: 2026-12-06 00:29
- setup: C9
- command: `py tap.py disc_match_P2b chA=P2b chC=P4 mass=110g tool=pen drop=2cm spot=24cm_past_A:5 chA=P2b chC=P4 mass=110g tool=finger spot=24cm_past_A:5 chA=P2b chC=P4 mass=110g tool=pen drop=2cm spot=24cm_past_C:5 chA=P2b chC=P4 mass=110g tool=finger spot=24cm_past_C:5 --discs AC --thr 60 --enter --config C9`
- blocks: chA=P2b chC=P4 mass=110g tool=pen drop=2cm spot=24cm_past_A x5; chA=P2b chC=P4 mass=110g tool=finger spot=24cm_past_A x5; chA=P2b chC=P4 mass=110g tool=pen drop=2cm spot=24cm_past_C x5; chA=P2b chC=P4 mass=110g tool=finger spot=24cm_past_C x5
- discs: AC
- capture: 166.7 kS/s per disc, pre 20 ms, post 30 ms, trigger 60 mV, armed by Enter before every tap
- code: files-6cfc98047f | cap-1.4 fs=500000 ring=30000 | 3.4.0; MicroPython v1.29.0 on 2026-08-24 | metrics v2

## Summary (automatic)
- 20 taps, 20 good (metrics v2: <15 kHz, shared onset threshold, discs AC)
- chA=P2b chC=P4 mass=110g tool=pen drop=2cm spot=24cm_past_A: n=5 | first A5 B0 C0 | peak mV 1033/81/1425 | early mV 1033/72/1384
- chA=P2b chC=P4 mass=110g tool=finger spot=24cm_past_A: n=5 | first A1 B0 C4 | peak mV 456/26/275 | early mV 41/11/35
- chA=P2b chC=P4 mass=110g tool=pen drop=2cm spot=24cm_past_C: n=5 | first A0 B0 C5 | peak mV 1087/80/1429 | early mV 1079/80/1386
- chA=P2b chC=P4 mass=110g tool=finger spot=24cm_past_C: n=5 | first A0 B0 C5 | peak mV 766/81/1211 | early mV 8/11/75
- noise (rms, quiet window) mV <15 kHz 1.0/2.8/0.7 | raw 2.9/10.5/1.9  [A/B/C]
