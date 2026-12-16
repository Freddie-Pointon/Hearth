# T007 two_disc

- date: 2026-11-17 01:10
- setup: C6
- command: `py tap.py two_disc pos=beyondW strength=firm:5 pos=beyondB strength=firm:5 pos=middle strength=firm:5 --config C6`
- blocks: pos=beyondW strength=firm x5; pos=beyondB strength=firm x5; pos=middle strength=firm x5
- capture: 166.7 kS/s per disc, pre 20 ms, post 30 ms, trigger 30 mV
- code: files-3bb5d0deb8 | cap-1.0 fs=500000 ring=30000 | 3.4.0; MicroPython v1.29.0 on 2026-08-24

## Summary (automatic)
- 18 taps, 15 good (3 excluded: desk not quiet at the start of the capture)
- pos=beyondW strength=firm: n=5 | first A2 B0 C3 | peak mV 34/59/23 | early mV 12/20/18
- pos=beyondB strength=firm: n=5 | first A0 B3 C2 | peak mV 35/70/20 | early mV 13/26/15
- pos=middle strength=firm: n=5 | first A0 B2 C3 | peak mV 23/43/26 | early mV 9/22/24
- noise (rms, quiet window) mV 1.8/2.7/3.7  [A/B/C]
