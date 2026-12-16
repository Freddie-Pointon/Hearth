# T023 finger_double

- date: 2026-11-19 00:46
- setup: C9
- command: `py tap.py finger_double --double pos=beyondA strength=finger:5 pos=beyondB strength=finger:5 pos=middle strength=finger:5 --discs AB --thr 30 --config C9`
- mode: double tap (one ARMED = one double tap); discs used: AB
- blocks: pos=beyondA strength=finger x5; pos=beyondB strength=finger x5; pos=middle strength=finger x5
- capture: 166.7 kS/s per disc, snapshots pre 10 / post 15 ms around each tap; trigger on fast rises (sample minus the mean of the previous 2 ms) above 30 mV for 3 samples in a row
- double tap: 2nd tap 100-400 ms after tap 1; ringing 'died' once every disc < 50 % of the trigger for 5 ms (report only); envelope 450 ms
- code: files-b004dcb0fc | cap-1.4 fs=500000 ring=30000 | 3.4.0; MicroPython v1.29.0 on 2026-08-24 | Pico heap free 147 KB

## Summary (automatic)
- 15 events, 15 double taps detected (2nd tap 100-400 ms after tap 1, fast-rise trigger 30 mV)  | discs used: AB
- Pico processing lag (max per event) ms 11 (11-11)  [overrun above 51 ms]
- pos=beyondA strength=finger: double 5/5 | gap ms 218 (141-227) | ringing died after ms - | tap1 first A1 B4, lag A->B us -274 (-1192-62) | tap2 first A3 B2, lag A->B us 56 (-772-344)
- pos=beyondB strength=finger: double 5/5 | gap ms 210 (197-229) | ringing died after ms - | tap1 first A0 B5, lag A->B us -1543 (-1912--880) | tap2 first A0 B5, lag A->B us -1051 (-1828--670)
- pos=middle strength=finger: double 5/5 | gap ms 215 (199-227) | ringing died after ms - | tap1 first A1 B4, lag A->B us -28 (-1432-14) | tap2 first A2 B3, lag A->B us -10 (-1606-26)
