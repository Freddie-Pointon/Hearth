# T047 location_swap_finger

- date: 2026-12-05 14:51
- setup: C9
- command: `py tap.py location_swap_finger swap=leads+positions chA=P4 chC=P3 P4_at=centre_side P3_at=edge_side mass=110g tool=finger spot=centre_side:10 swap=leads+positions chA=P4 chC=P3 P4_at=centre_side P3_at=edge_side mass=110g tool=finger spot=edge_side:10 --discs AC --thr 60 --enter --config C9`
- blocks: swap=leads+positions chA=P4 chC=P3 P4_at=centre_side P3_at=edge_side mass=110g tool=finger spot=centre_side x10; swap=leads+positions chA=P4 chC=P3 P4_at=centre_side P3_at=edge_side mass=110g tool=finger spot=edge_side x10
- discs: AC
- capture: 166.7 kS/s per disc, pre 20 ms, post 30 ms, trigger 60 mV, armed by Enter before every tap
- code: files-6cfc98047f | cap-1.4 fs=500000 ring=30000 | 3.4.0; MicroPython v1.29.0 on 2026-08-24 | metrics v2

## Summary (automatic)
- 21 taps, 20 good (metrics v2: <15 kHz, shared onset threshold, discs AC) | excluded: 0 not quiet at the start, 1 no onset, 0 flagged bad
- swap=leads+positions chA=P4 chC=P3 P4_at=centre_side P3_at=edge_side mass=110g tool=finger spot=centre_side: n=10 | first A10 B0 C0 | peak mV 222/5/637 | early mV 28/3/7
- swap=leads+positions chA=P4 chC=P3 P4_at=centre_side P3_at=edge_side mass=110g tool=finger spot=edge_side: n=10 | first A2 B0 C8 | peak mV 399/5/1247 | early mV 42/3/27
- noise (rms, quiet window) mV <15 kHz 1.0/1.0/0.8 | raw 2.9/2.5/2.4  [A/B/C]
