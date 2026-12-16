# T008 double_tap

- date: 2026-11-17 01:35
- setup: C6
- command: `py tap.py double_tap --double pos=beyondW:5 pos=beyondB:5 --discs AB --config C6`
- mode: double tap (one ARMED = one double tap); discs used: AB
- blocks: pos=beyondW x5; pos=beyondB x5
- capture: 166.7 kS/s per disc, snapshots pre 10 / post 15 ms around each tap, trigger 30 mV
- double tap: 2nd tap within 250 ms; re-arm once every disc < 50 % of the trigger for 5 ms; envelope 400 ms
- code: files-f18fdcb52a | cap-1.1 fs=500000 ring=30000 | 3.4.0; MicroPython v1.29.0 on 2026-08-24 | Pico heap free 149 KB

## Summary (automatic)
- 10 events, 6 double taps detected (2nd tap within 250 ms)  | discs used: AB
- pos=beyondW: double 4/5 | gap ms 227 (63-245) | re-armed after ms 34 (18-34) | tap1 first A4 B1, lag A->B us 464 (-5356-728) | tap2 first A1 B3, lag A->B us -3016 (-4036-332)
- pos=beyondB: double 2/5 | gap ms 137 (39-236) | re-armed after ms 78 (16-166) | tap1 first A0 B5, lag A->B us -436 (-2020--268) | tap2 first A0 B1, lag A->B us -970
