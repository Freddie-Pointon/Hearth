# T003 taped_leads

- date: 2026-11-17 00:09
- setup: C3
- command: `py tap.py taped_leads near=A strength=firm:1 near=B strength=firm:1 near=C strength=firm:1 --config C3`
- blocks: near=A strength=firm x1; near=B strength=firm x1; near=C strength=firm x1
- capture: 166.7 kS/s per disc, pre 20 ms, post 30 ms, trigger 30 mV
- code: files-3bb5d0deb8 | cap-1.0 fs=500000 ring=30000 | 3.4.0; MicroPython v1.29.0 on 2026-08-24

## Summary (automatic)
- 3 taps, 3 good
- near=A strength=firm: n=1 | first A1 B0 C0 | peak mV 31/26/25 | early mV 17/11/17
- near=B strength=firm: n=1 | first A1 B0 C0 | peak mV 33/31/26 | early mV 29/14/15
- near=C strength=firm: n=1 | first A1 B0 C0 | peak mV 39/35/33 | early mV 37/24/23
- noise (rms, quiet window) mV 1.9/1.7/1.7  [A/B/C]
