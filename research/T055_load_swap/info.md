# T055 load_swap

- date: 2026-12-06 01:06
- setup: C9
- command: `py tap.py load_swap chA=P4 chC=P6 load_A=bottle load_C=jar tool=pen drop=2cm spot=24cm_past_A:5 chA=P4 chC=P6 load_A=bottle load_C=jar tool=finger spot=24cm_past_A:5 chA=P4 chC=P6 load_A=bottle load_C=jar tool=pen drop=2cm spot=24cm_past_C:5 chA=P4 chC=P6 load_A=bottle load_C=jar tool=finger spot=24cm_past_C:5 --discs AC --thr 60 --enter --config C9`
- blocks: chA=P4 chC=P6 load_A=bottle load_C=jar tool=pen drop=2cm spot=24cm_past_A x5; chA=P4 chC=P6 load_A=bottle load_C=jar tool=finger spot=24cm_past_A x5; chA=P4 chC=P6 load_A=bottle load_C=jar tool=pen drop=2cm spot=24cm_past_C x5; chA=P4 chC=P6 load_A=bottle load_C=jar tool=finger spot=24cm_past_C x5
- discs: AC
- capture: 166.7 kS/s per disc, pre 20 ms, post 30 ms, trigger 60 mV, armed by Enter before every tap
- code: files-6cfc98047f | cap-1.4 fs=500000 ring=30000 | 3.4.0; MicroPython v1.29.0 on 2026-08-24 | metrics v2

## Summary (automatic)
- 20 taps, 20 good (metrics v2: <15 kHz, shared onset threshold, discs AC)
- chA=P4 chC=P6 load_A=bottle load_C=jar tool=pen drop=2cm spot=24cm_past_A: n=5 | first A5 B0 C0 | peak mV 1689/61/1125 | early mV 1689/61/1125
- chA=P4 chC=P6 load_A=bottle load_C=jar tool=finger spot=24cm_past_A: n=5 | first A5 B0 C0 | peak mV 556/47/655 | early mV 78/9/11
- chA=P4 chC=P6 load_A=bottle load_C=jar tool=pen drop=2cm spot=24cm_past_C: n=5 | first A0 B0 C5 | peak mV 1622/70/1270 | early mV 1622/70/1270
- chA=P4 chC=P6 load_A=bottle load_C=jar tool=finger spot=24cm_past_C: n=5 | first A4 B0 C1 | peak mV 1333/91/1452 | early mV 72/12/62
- noise (rms, quiet window) mV <15 kHz 0.9/3.1/0.7 | raw 2.4/10.4/1.9  [A/B/C]
