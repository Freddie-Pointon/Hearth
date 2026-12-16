# T018 pen_double

- date: 2026-11-18 23:59
- setup: C8
- command: `py tap.py pen_double --double pos=beyondA strength=pen:5 pos=beyondB strength=pen:5 pos=middle strength=pen:5 --discs AB --thr 40 --config C8`
- mode: double tap (one ARMED = one double tap); discs used: AB
- blocks: pos=beyondA strength=pen x5; pos=beyondB strength=pen x5; pos=middle strength=pen x5
- capture: 166.7 kS/s per disc, snapshots pre 10 / post 15 ms around each tap; trigger on fast rises (sample minus the mean of the previous 2 ms) above 40 mV for 3 samples in a row
- double tap: 2nd tap 100-400 ms after tap 1; ringing 'died' once every disc < 50 % of the trigger for 5 ms (report only); envelope 450 ms
- code: files-b004dcb0fc | cap-1.4 fs=500000 ring=30000 | 3.4.0; MicroPython v1.29.0 on 2026-08-24 | Pico heap free 147 KB

## Summary (automatic)
- 15 events, 15 double taps detected (2nd tap 100-400 ms after tap 1, fast-rise trigger 40 mV)  | discs used: AB
- Pico processing lag (max per event) ms 11 (11-11)  [overrun above 51 ms]
- pos=beyondA strength=pen: double 5/5 | gap ms 241 (220-253) | ringing died after ms 62 (49-68) | tap1 first A5 B0, lag A->B us 86 (74-98) | tap2 first A4 B1, lag A->B us 86 (-4-98)
- pos=beyondB strength=pen: double 5/5 | gap ms 241 (221-261) | ringing died after ms 48 (47-63) | tap1 first A0 B5, lag A->B us -76 (-82--70) | tap2 first A0 B5, lag A->B us -82 (-124--76)
- pos=middle strength=pen: double 5/5 | gap ms 270 (250-286) | ringing died after ms 63 (62-63) | tap1 first A4 B1, lag A->B us 26 (-10-68) | tap2 first A4 B1, lag A->B us 20 (-16-62)
