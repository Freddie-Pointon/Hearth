# T033 weight_A_sweep

- date: 2026-12-03 15:53
- setup: C?
- command: `py tap.py weight_A_sweep --sweep 40 --dist 15 30 --taps 3 --tags mount_a=102g --thr 40`
- blocks: angle=0 dist=15 tool=pen mount_a=102g x3; angle=40 dist=15 tool=pen mount_a=102g x3; angle=80 dist=15 tool=pen mount_a=102g x3; angle=120 dist=15 tool=pen mount_a=102g x3; angle=160 dist=15 tool=pen mount_a=102g x3; angle=200 dist=15 tool=pen mount_a=102g x3; angle=240 dist=15 tool=pen mount_a=102g x3; angle=280 dist=15 tool=pen mount_a=102g x3; angle=320 dist=15 tool=pen mount_a=102g x3; angle=0 dist=30 tool=pen mount_a=102g x3; angle=40 dist=30 tool=pen mount_a=102g x3; angle=80 dist=30 tool=pen mount_a=102g x3; angle=120 dist=30 tool=pen mount_a=102g x3; angle=160 dist=30 tool=pen mount_a=102g x3; angle=200 dist=30 tool=pen mount_a=102g x3; angle=240 dist=30 tool=pen mount_a=102g x3; angle=280 dist=30 tool=pen mount_a=102g x3; angle=320 dist=30 tool=pen mount_a=102g x3
- discs: ABC
- capture: 166.7 kS/s per disc, pre 20 ms, post 30 ms, trigger 40 mV
- code: files-e38533a183 | cap-1.4 fs=500000 ring=30000 | 3.4.0; MicroPython v1.29.0 on 2026-08-24 | metrics v2

## Summary (automatic)
- 32 taps, 32 good (metrics v2: <15 kHz, shared onset threshold, discs ABC)
- angle=0 dist=15 tool=pen mount_a=102g: n=3 | first A3 B0 C0 | peak mV 747/202/660 | early mV 551/202/175
- angle=40 dist=15 tool=pen mount_a=102g: n=3 | first A2 B1 C0 | peak mV 559/126/395 | early mV 559/126/149
- angle=80 dist=15 tool=pen mount_a=102g: n=3 | first A0 B3 C0 | peak mV 390/158/247 | early mV 390/158/144
- angle=120 dist=15 tool=pen mount_a=102g: n=3 | first A0 B3 C0 | peak mV 444/162/359 | early mV 444/148/202
- angle=160 dist=15 tool=pen mount_a=102g: n=3 | first A0 B3 C0 | peak mV 434/188/240 | early mV 372/172/214
- angle=200 dist=15 tool=pen mount_a=102g: n=3 | first A0 B3 C0 | peak mV 450/108/258 | early mV 225/108/230
- angle=240 dist=15 tool=pen mount_a=102g: n=3 | first A3 B0 C0 | peak mV 377/97/227 | early mV 193/97/115
- angle=280 dist=15 tool=pen mount_a=102g: n=3 | first A3 B0 C0 | peak mV 325/97/268 | early mV 249/96/137
- angle=320 dist=15 tool=pen mount_a=102g: n=3 | first A3 B0 C0 | peak mV 428/94/207 | early mV 243/94/120
- angle=0 dist=30 tool=pen mount_a=102g: n=3 | first A3 B0 C0 | peak mV 649/146/272 | early mV 440/146/172
- angle=40 dist=30 tool=pen mount_a=102g: n=2 | first A1 B1 C0 | peak mV 330/96/118 | early mV 218/96/74
- noise (rms, quiet window) mV <15 kHz 0.8/1.6/0.7 | raw 2.3/6.1/2.1  [A/B/C]
