# T013 light_taps

- date: 2026-11-17 16:09
- setup: C7
- command: `py tap.py light_taps pos=beyondA strength=light:5 pos=beyondA strength=medium:5 --thr 20 --config C7`
- blocks: pos=beyondA strength=light x5; pos=beyondA strength=medium x5
- capture: 166.7 kS/s per disc, pre 20 ms, post 30 ms, trigger 20 mV
- code: files-8e5e46a84d | cap-1.4 fs=500000 ring=30000 | 3.4.0; MicroPython v1.29.0 on 2026-08-24

## Summary (automatic)
- 10 taps, 10 good
- pos=beyondA strength=light: n=5 | first A5 B0 C0 | peak mV 32/14/10 | early mV 32/8/6
- pos=beyondA strength=medium: n=5 | first A2 B3 C0 | peak mV 23/18/8 | early mV 17/13/6
- noise (rms, quiet window) mV 1.8/1.7/1.9  [A/B/C]
