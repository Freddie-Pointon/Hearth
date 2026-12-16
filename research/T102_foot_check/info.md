# T102 foot_check

- date: 2026-12-15 14:58
- setup: C21
- command: `py tap.py foot_check foot=A tool=pen:3 foot=B tool=pen:3 foot=C tool=pen:3 --double --thr 30 --min-gap 180 --config C21`
- mode: double tap (one ARMED = one double tap); discs used: ABC
- blocks: foot=A tool=pen x3; foot=B tool=pen x3; foot=C tool=pen x3
- capture: 166.7 kS/s per disc, snapshots pre 10 / post 15 ms around each tap; trigger on fast rises (sample minus the mean of the previous 2 ms) above 30 mV for 3 samples in a row
- double tap: 2nd tap 180-400 ms after tap 1; ringing 'died' once every disc < 50 % of the trigger for 5 ms (report only); envelope 450 ms
- sharpness gate: off
- code: files-4fbff61817 | cap-2.1 fs=500000 ring=30000 | 3.4.0; MicroPython v1.29.0 on 2026-08-24 | Pico heap free 70 KB
