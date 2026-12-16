# T011 table2_two_disc

- date: 2026-11-17 15:59
- setup: C7
- command: `py tap.py table2_two_disc pos=beyondA strength=firm:5 pos=beyondB strength=firm:5 pos=middle strength=firm:5 --config C7`
- blocks: pos=beyondA strength=firm x5; pos=beyondB strength=firm x5; pos=middle strength=firm x5
- capture: 166.7 kS/s per disc, pre 20 ms, post 30 ms, trigger 30 mV
- code: files-8e5e46a84d | cap-1.4 fs=500000 ring=30000 | 3.4.0; MicroPython v1.29.0 on 2026-08-24

## Summary (automatic)
- 20 taps, 15 good (5 excluded: desk not quiet at the start of the capture)
- pos=beyondA strength=firm: n=5 | first A5 B0 C0 | peak mV 89/19/9 | early mV 89/12/6
- pos=beyondB strength=firm: n=5 | first A0 B4 C1 | peak mV 21/49/9 | early mV 21/38/7
- pos=middle strength=firm: n=5 | first A3 B2 C0 | peak mV 44/33/12 | early mV 44/33/6
- noise (rms, quiet window) mV 1.8/1.8/1.9  [A/B/C]
