# T103 foot_check

- date: 2026-12-15 14:59
- setup: C21
- command: `py tap.py foot_check foot=A tool=finger:3 foot=B tool=finger:3 foot=C tool=finger:3 --double --thr 30 --min-gap 180 --config C21`
- mode: double tap (one ARMED = one double tap); discs used: ABC
- blocks: foot=A tool=finger x3; foot=B tool=finger x3; foot=C tool=finger x3
- capture: 166.7 kS/s per disc, snapshots pre 10 / post 15 ms around each tap; trigger on fast rises (sample minus the mean of the previous 2 ms) above 30 mV for 3 samples in a row
- double tap: 2nd tap 180-400 ms after tap 1; ringing 'died' once every disc < 50 % of the trigger for 5 ms (report only); envelope 450 ms
- sharpness gate: off
- code: files-4fbff61817 | cap-2.1 fs=500000 ring=30000 | 3.4.0; MicroPython v1.29.0 on 2026-08-24 | Pico heap free 70 KB

## Summary (automatic)
- 9 events, 8 double taps detected (2nd tap 180-400 ms after tap 1, fast-rise trigger 30 mV)  | discs used: ABC
- Pico processing lag (max per event) ms 11 (11-11)  [overrun above 51 ms]
- foot=A tool=finger: double 3/3 | gap ms 193 (190-196) | ringing died after ms 161 (146-178) | tap1 first A3 B0 C0, lag A->B us 4598 (4394-4802) | tap2 first A3 B0 C0, lag A->B us 3242 (3086-4832)
- foot=B tool=finger: double 3/3 | gap ms 226 (181-235) | ringing died after ms 149 (122-201) | tap1 first A0 B3 C0, lag A->B us -721 (-964--478) | tap2 first A0 B3 C0, lag A->B us -898
- foot=C tool=finger: double 2/3 | gap ms 211 (207-216) | ringing died after ms 153 (148-180) | tap1 first A0 B0 C3, lag A->B us -1954 (-2644--1264) | tap2 first A0 B0 C2, lag A->B us -3019 (-3490--2548)
