# T009 double_tap

- date: 2026-11-17 01:42
- setup: C6
- command: `py tap.py double_tap --double pos=beyondW:5 pos=beyondB:5 --discs AB --config C6`
- mode: double tap (one ARMED = one double tap); discs used: AB
- blocks: pos=beyondW x5; pos=beyondB x5
- capture: 166.7 kS/s per disc, snapshots pre 10 / post 15 ms around each tap, trigger 30 mV
- double tap: 2nd tap 100-400 ms after tap 1; ringing 'died' once every disc < 50 % of the trigger for 5 ms (report only); envelope 450 ms
- code: files-d605a0e217 | cap-1.2 fs=500000 ring=30000 | 3.4.0; MicroPython v1.29.0 on 2026-08-24 | Pico heap free 149 KB

## Summary (automatic)
- 10 events, 6 double taps detected (2nd tap 100-400 ms after tap 1)  | discs used: AB
- pos=beyondW: double 1/5 | gap ms 318 | ringing died after ms 33 (18-52) | tap1 first A2 B3, lag A->B us 470 (-3226-692) | tap2 first A0 B1, lag A->B us -14158
- pos=beyondB: double 5/5 | gap ms 309 (297-312) | ringing died after ms 71 (21-223) | tap1 first A2 B3, lag A->B us -22 (-616-4520) | tap2 first A1 B4, lag A->B us -382 (-2800-4292)
