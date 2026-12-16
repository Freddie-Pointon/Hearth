# T012 table2_two_disc

- date: 2026-11-17 16:04
- setup: C7
- command: `py tap.py table2_two_disc pos=beyondA strength=firm:5 pos=beyondB strength=firm:5 pos=middle strength=firm:5 --config C7`
- blocks: pos=beyondA strength=firm x5; pos=beyondB strength=firm x5; pos=middle strength=firm x5
- capture: 166.7 kS/s per disc, pre 20 ms, post 30 ms, trigger 30 mV
- code: files-8e5e46a84d | cap-1.4 fs=500000 ring=30000 | 3.4.0; MicroPython v1.29.0 on 2026-08-24

## Summary (automatic)
- 15 taps, 15 good
- pos=beyondA strength=firm: n=5 | first A5 B0 C0 | peak mV 36/15/8 | early mV 36/8/7
- pos=beyondB strength=firm: n=5 | first A2 B3 C0 | peak mV 41/36/8 | early mV 20/25/6
- pos=middle strength=firm: n=5 | first A2 B3 C0 | peak mV 39/29/11 | early mV 39/29/7
- noise (rms, quiet window) mV 1.9/1.8/2.0  [A/B/C]
