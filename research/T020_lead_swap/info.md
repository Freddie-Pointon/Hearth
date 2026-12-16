# T020 lead_swap

- date: 2026-11-19 00:27
- setup: C9
- command: `py tap.py lead_swap pos=middle strength=pen swap=AB:5 --discs AB --config C9`
- blocks: pos=middle strength=pen swap=AB x5
- discs: AB
- capture: 166.7 kS/s per disc, pre 20 ms, post 30 ms, trigger 30 mV
- code: files-b004dcb0fc | cap-1.4 fs=500000 ring=30000 | 3.4.0; MicroPython v1.29.0 on 2026-08-24 | metrics v2

## Summary (automatic)
- 5 taps, 5 good (metrics v2: <15 kHz, shared onset threshold, discs AB)
- pos=middle strength=pen swap=AB: n=5 | first A0 B5 C0 | peak mV 574/704/4 | early mV 574/704/4
- noise (rms, quiet window) mV <15 kHz 0.8/1.5/0.6 | raw 2.3/6.4/1.8  [A/B/C]
