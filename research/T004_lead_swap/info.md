# T004 lead_swap

- date: 2026-11-17 00:25
- setup: C4
- command: `py tap.py lead_swap tapped=discC swap=AC strength=firm:3 tapped=discB swap=AC strength=firm:3 --config C4`
- blocks: tapped=discC swap=AC strength=firm x3; tapped=discB swap=AC strength=firm x3
- capture: 166.7 kS/s per disc, pre 20 ms, post 30 ms, trigger 30 mV
- code: files-3bb5d0deb8 | cap-1.0 fs=500000 ring=30000 | 3.4.0; MicroPython v1.29.0 on 2026-08-24

## Summary (automatic)
- 1 taps, 0 good (1 excluded: desk not quiet at the start of the capture)
