# T046 lead_swap_finger

- date: 2026-12-05 14:39
- setup: C9
- command: `py tap.py lead_swap_finger swap=leads chA=P4 chC=P3 mass_P3=110g mass_P4=110g tool=finger spot=24cm_past_P3:10 swap=leads chA=P4 chC=P3 mass_P3=110g mass_P4=110g tool=finger spot=24cm_past_P4:10 --discs AC --thr 60 --enter --config C9`
- blocks: swap=leads chA=P4 chC=P3 mass_P3=110g mass_P4=110g tool=finger spot=24cm_past_P3 x10; swap=leads chA=P4 chC=P3 mass_P3=110g mass_P4=110g tool=finger spot=24cm_past_P4 x10
- discs: AC
- capture: 166.7 kS/s per disc, pre 20 ms, post 30 ms, trigger 60 mV, armed by Enter before every tap
- code: files-6cfc98047f | cap-1.4 fs=500000 ring=30000 | 3.4.0; MicroPython v1.29.0 on 2026-08-24 | metrics v2

## Summary (automatic)
- 20 taps, 20 good (metrics v2: <15 kHz, shared onset threshold, discs AC)
- swap=leads chA=P4 chC=P3 mass_P3=110g mass_P4=110g tool=finger spot=24cm_past_P3: n=10 | first A10 B0 C0 | peak mV 446/5/385 | early mV 47/3/6
- swap=leads chA=P4 chC=P3 mass_P3=110g mass_P4=110g tool=finger spot=24cm_past_P4: n=10 | first A10 B0 C0 | peak mV 1262/5/513 | early mV 91/4/7
- noise (rms, quiet window) mV <15 kHz 0.9/1.0/0.8 | raw 2.8/2.4/2.2  [A/B/C]
