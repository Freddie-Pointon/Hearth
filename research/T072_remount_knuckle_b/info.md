# T072 remount_knuckle_b

- date: 2026-12-07 12:20
- setup: C13
- command: `py tap.py remount_knuckle_b --double --sweep 30 --taps 3 --dist 12 --tool knuckle --tags side=10 chA=P2b chB=P4 chC=P3 paper=holes remount=1 --thr 40 --config C13`
- mode: double tap (one ARMED = one double tap); discs used: ABC
- blocks: angle=0 dist=12 tool=knuckle side=10 chA=P2b chB=P4 chC=P3 paper=holes remount=1 x3; angle=30 dist=12 tool=knuckle side=10 chA=P2b chB=P4 chC=P3 paper=holes remount=1 x3; angle=60 dist=12 tool=knuckle side=10 chA=P2b chB=P4 chC=P3 paper=holes remount=1 x3; angle=90 dist=12 tool=knuckle side=10 chA=P2b chB=P4 chC=P3 paper=holes remount=1 x3; angle=120 dist=12 tool=knuckle side=10 chA=P2b chB=P4 chC=P3 paper=holes remount=1 x3; angle=150 dist=12 tool=knuckle side=10 chA=P2b chB=P4 chC=P3 paper=holes remount=1 x3; angle=180 dist=12 tool=knuckle side=10 chA=P2b chB=P4 chC=P3 paper=holes remount=1 x3; angle=210 dist=12 tool=knuckle side=10 chA=P2b chB=P4 chC=P3 paper=holes remount=1 x3; angle=240 dist=12 tool=knuckle side=10 chA=P2b chB=P4 chC=P3 paper=holes remount=1 x3; angle=270 dist=12 tool=knuckle side=10 chA=P2b chB=P4 chC=P3 paper=holes remount=1 x3; angle=300 dist=12 tool=knuckle side=10 chA=P2b chB=P4 chC=P3 paper=holes remount=1 x3; angle=330 dist=12 tool=knuckle side=10 chA=P2b chB=P4 chC=P3 paper=holes remount=1 x3
- capture: 166.7 kS/s per disc, snapshots pre 10 / post 15 ms around each tap; trigger on fast rises (sample minus the mean of the previous 2 ms) above 40 mV for 3 samples in a row
- double tap: 2nd tap 100-400 ms after tap 1; ringing 'died' once every disc < 50 % of the trigger for 5 ms (report only); envelope 450 ms
- code: files-78655f14f6 | cap-1.7a fs=500000 ring=30000 | 3.4.0; MicroPython v1.29.0 on 2026-08-24 | Pico heap free 73 KB

## Summary (automatic)
- 1 events, 0 double taps detected (2nd tap 100-400 ms after tap 1, fast-rise trigger 40 mV)  | discs used: ABC
- Pico processing lag (max per event) ms 11  [overrun above 51 ms]
- angle=0 dist=12 tool=knuckle side=10 chA=P2b chB=P4 chC=P3 paper=holes remount=1: double 0/1 | gap ms - | ringing died after ms 79 | tap1 first A0 B1 C0, lag A->B us -982
