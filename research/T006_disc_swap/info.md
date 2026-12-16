# T006 disc_swap

- date: 2026-11-17 00:37
- setup: C5
- command: `py tap.py disc_swap tapped=cornerC swap=discs strength=firm:3 tapped=cornerB swap=discs strength=firm:3 --config C5`
- blocks: tapped=cornerC swap=discs strength=firm x3; tapped=cornerB swap=discs strength=firm x3
- capture: 166.7 kS/s per disc, pre 20 ms, post 30 ms, trigger 30 mV
- code: files-3bb5d0deb8 | cap-1.0 fs=500000 ring=30000 | 3.4.0; MicroPython v1.29.0 on 2026-08-24

## Summary (automatic)
- 6 taps, 6 good
- tapped=cornerC swap=discs strength=firm: n=3 | first A0 B3 C0 | peak mV 22/44/39 | early mV 11/20/10
- tapped=cornerB swap=discs strength=firm: n=3 | first A0 B3 C0 | peak mV 28/53/57 | early mV 16/20/28
- noise (rms, quiet window) mV 1.6/2.2/1.8  [A/B/C]
