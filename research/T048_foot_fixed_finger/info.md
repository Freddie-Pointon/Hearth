# T048 foot_fixed_finger

- date: 2026-12-05 15:06
- setup: C9
- command: `py tap.py foot_fixed_finger chA=P4 chC=P3 P4_at=centre_side P3_at=edge_side mass=110g foot_C=flattened tool=finger spot=centre_side:10 chA=P4 chC=P3 P4_at=centre_side P3_at=edge_side mass=110g foot_C=flattened tool=finger spot=edge_side:10 --discs AC --thr 60 --enter --config C9`
- blocks: chA=P4 chC=P3 P4_at=centre_side P3_at=edge_side mass=110g foot_C=flattened tool=finger spot=centre_side x10; chA=P4 chC=P3 P4_at=centre_side P3_at=edge_side mass=110g foot_C=flattened tool=finger spot=edge_side x10
- discs: AC
- capture: 166.7 kS/s per disc, pre 20 ms, post 30 ms, trigger 60 mV, armed by Enter before every tap
- code: files-6cfc98047f | cap-1.4 fs=500000 ring=30000 | 3.4.0; MicroPython v1.29.0 on 2026-08-24 | metrics v2

## Summary (automatic)
- 20 taps, 20 good (metrics v2: <15 kHz, shared onset threshold, discs AC)
- chA=P4 chC=P3 P4_at=centre_side P3_at=edge_side mass=110g foot_C=flattened tool=finger spot=centre_side: n=10 | first A6 B0 C4 | peak mV 204/5/608 | early mV 56/3/14
- chA=P4 chC=P3 P4_at=centre_side P3_at=edge_side mass=110g foot_C=flattened tool=finger spot=edge_side: n=10 | first A10 B0 C0 | peak mV 381/5/682 | early mV 78/3/46
- noise (rms, quiet window) mV <15 kHz 1.1/1.0/1.9 | raw 2.9/2.4/2.8  [A/B/C]
