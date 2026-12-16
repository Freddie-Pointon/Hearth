# T010 double_tap

- date: 2026-11-17 01:52
- setup: C6
- command: `py tap.py double_tap --double pos=beyondW:5 pos=beyondB:5 --discs AB --config C6`
- mode: double tap (one ARMED = one double tap); discs used: AB
- blocks: pos=beyondW x5; pos=beyondB x5
- capture: 166.7 kS/s per disc, snapshots pre 10 / post 15 ms around each tap; trigger on fast rises (sample minus the mean of the previous 2 ms) above 15 mV for 3 samples in a row
- double tap: 2nd tap 100-400 ms after tap 1; ringing 'died' once every disc < 50 % of the trigger for 5 ms (report only); envelope 450 ms
- code: files-34732d4e9f | cap-1.3 fs=500000 ring=30000 | 3.4.0; MicroPython v1.29.0 on 2026-08-24 | Pico heap free 147 KB

## Summary (automatic)
- 20 events, 0 double taps detected (2nd tap 100-400 ms after tap 1, fast-rise trigger 15 mV), 20 excluded (flagged or capture error)  | discs used: AB
