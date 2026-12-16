# T045 finger_mass_both

- date: 2026-12-05 14:09
- setup: C9
- command: `py tap.py finger_mass_both mass_a=198g mass_c=110g tool=finger spot=24cm_past_A:10 mass_a=198g mass_c=110g tool=finger spot=24cm_past_C:10 --discs AC --thr 60 --enter --config C9`
- blocks: mass_a=198g mass_c=110g tool=finger spot=24cm_past_A x10; mass_a=198g mass_c=110g tool=finger spot=24cm_past_C x10
- discs: AC
- capture: 166.7 kS/s per disc, pre 20 ms, post 30 ms, trigger 60 mV, armed by Enter before every tap
- code: files-6cfc98047f | cap-1.4 fs=500000 ring=30000 | 3.4.0; MicroPython v1.29.0 on 2026-08-24 | metrics v2

## Summary (automatic)
- 20 taps, 20 good (metrics v2: <15 kHz, shared onset threshold, discs AC)
- mass_a=198g mass_c=110g tool=finger spot=24cm_past_A: n=10 | first A0 B0 C10 | peak mV 437/5/381 | early mV 7/3/55
- mass_a=198g mass_c=110g tool=finger spot=24cm_past_C: n=10 | first A0 B0 C10 | peak mV 355/5/1168 | early mV 9/3/86
- noise (rms, quiet window) mV <15 kHz 1.1/1.1/0.7 | raw 3.5/2.6/1.9  [A/B/C]
