# T073 remount_knuckle_b

- date: 2026-12-07 12:20
- setup: C13
- command: `py tap.py remount_knuckle_b --double --sweep 30 --taps 3 --dist 12 --tool knuckle --tags side=10 chA=P2b chB=P4 chC=P3 paper=holes remount=1 --thr 40 --config C13`
- mode: double tap (one ARMED = one double tap); discs used: ABC
- blocks: angle=0 dist=12 tool=knuckle side=10 chA=P2b chB=P4 chC=P3 paper=holes remount=1 x3; angle=30 dist=12 tool=knuckle side=10 chA=P2b chB=P4 chC=P3 paper=holes remount=1 x3; angle=60 dist=12 tool=knuckle side=10 chA=P2b chB=P4 chC=P3 paper=holes remount=1 x3; angle=90 dist=12 tool=knuckle side=10 chA=P2b chB=P4 chC=P3 paper=holes remount=1 x3; angle=120 dist=12 tool=knuckle side=10 chA=P2b chB=P4 chC=P3 paper=holes remount=1 x3; angle=150 dist=12 tool=knuckle side=10 chA=P2b chB=P4 chC=P3 paper=holes remount=1 x3; angle=180 dist=12 tool=knuckle side=10 chA=P2b chB=P4 chC=P3 paper=holes remount=1 x3; angle=210 dist=12 tool=knuckle side=10 chA=P2b chB=P4 chC=P3 paper=holes remount=1 x3; angle=240 dist=12 tool=knuckle side=10 chA=P2b chB=P4 chC=P3 paper=holes remount=1 x3; angle=270 dist=12 tool=knuckle side=10 chA=P2b chB=P4 chC=P3 paper=holes remount=1 x3; angle=300 dist=12 tool=knuckle side=10 chA=P2b chB=P4 chC=P3 paper=holes remount=1 x3; angle=330 dist=12 tool=knuckle side=10 chA=P2b chB=P4 chC=P3 paper=holes remount=1 x3
- capture: 166.7 kS/s per disc, snapshots pre 10 / post 15 ms around each tap; trigger on fast rises (sample minus the mean of the previous 2 ms) above 40 mV for 3 samples in a row
- double tap: 2nd tap 100-400 ms after tap 1; ringing 'died' once every disc < 50 % of the trigger for 5 ms (report only); envelope 450 ms
- code: files-78655f14f6 | cap-1.7a fs=500000 ring=30000 | 3.4.0; MicroPython v1.29.0 on 2026-08-24 | Pico heap free 73 KB

## Summary (automatic)
- 36 events, 33 double taps detected (2nd tap 100-400 ms after tap 1, fast-rise trigger 40 mV)  | discs used: ABC
- Pico processing lag (max per event) ms 11 (11-18)  [overrun above 51 ms]
- angle=0 dist=12 tool=knuckle side=10 chA=P2b chB=P4 chC=P3 paper=holes remount=1: double 3/3 | gap ms 225 (207-231) | ringing died after ms 168 | tap1 first A3 B0 C0, lag A->B us 296 (194-350) | tap2 first A2 B1 C0, lag A->B us 440 (-3442-830)
- angle=30 dist=12 tool=knuckle side=10 chA=P2b chB=P4 chC=P3 paper=holes remount=1: double 3/3 | gap ms 195 (100-204) | ringing died after ms 148 (146-150) | tap1 first A3 B0 C0, lag A->B us 266 (206-284) | tap2 first A2 B1 C0, lag A->B us 278 (254-302)
- angle=60 dist=12 tool=knuckle side=10 chA=P2b chB=P4 chC=P3 paper=holes remount=1: double 3/3 | gap ms 200 (195-203) | ringing died after ms 123 | tap1 first A0 B3 C0, lag A->B us -112 (-148--100) | tap2 first A2 B1 C0, lag A->B us 170 (-64-332)
- angle=90 dist=12 tool=knuckle side=10 chA=P2b chB=P4 chC=P3 paper=holes remount=1: double 3/3 | gap ms 212 (209-241) | ringing died after ms - | tap1 first A0 B3 C0, lag A->B us -1024 (-1120--1012) | tap2 first A0 B3 C0, lag A->B us -1096 (-1876--970)
- angle=120 dist=12 tool=knuckle side=10 chA=P2b chB=P4 chC=P3 paper=holes remount=1: double 3/3 | gap ms 223 (207-244) | ringing died after ms 220 (100-341) | tap1 first A0 B3 C0, lag A->B us -598 (-682--574) | tap2 first A0 B3 C0, lag A->B us -1252 (-1306--658)
- angle=150 dist=12 tool=knuckle side=10 chA=P2b chB=P4 chC=P3 paper=holes remount=1: double 3/3 | gap ms 194 (165-244) | ringing died after ms - | tap1 first A0 B1 C0, lag A->B us -568 | tap2 first A0 B3 C0, lag A->B us -1264 (-1762--508)
- angle=180 dist=12 tool=knuckle side=10 chA=P2b chB=P4 chC=P3 paper=holes remount=1: double 3/3 | gap ms 219 (196-229) | ringing died after ms 166 (160-293) | tap1 first A0 B3 C0, lag A->B us -616 (-640--586) | tap2 first A0 B3 C0, lag A->B us -1318 (-1534--754)
- angle=210 dist=12 tool=knuckle side=10 chA=P2b chB=P4 chC=P3 paper=holes remount=1: double 3/3 | gap ms 215 (203-229) | ringing died after ms 114 (114-171) | tap1 first A0 B3 C0, lag A->B us -664 (-982--604) | tap2 first A0 B3 C0, lag A->B us -1222 (-1390--1174)
- angle=240 dist=12 tool=knuckle side=10 chA=P2b chB=P4 chC=P3 paper=holes remount=1: double 3/3 | gap ms 200 (163-228) | ringing died after ms 210 | tap1 first A0 B0 C1, lag A->B us -760 | tap2 first A0 B0 C3, lag A->B us -766 (-1348--712)
- angle=270 dist=12 tool=knuckle side=10 chA=P2b chB=P4 chC=P3 paper=holes remount=1: double 1/3 | gap ms 216 | ringing died after ms 312 (174-449) | tap1 first A2 B1 C0, lag A->B us 356 (338-374) | tap2 first A1 B0 C0, lag A->B us 434
- angle=300 dist=12 tool=knuckle side=10 chA=P2b chB=P4 chC=P3 paper=holes remount=1: double 2/3 | gap ms 206 (202-210) | ringing died after ms 425 | tap1 first A2 B0 C0, lag A->B us 194 (134-254) | tap2 first A2 B0 C0, lag A->B us 170 (128-212)
- angle=330 dist=12 tool=knuckle side=10 chA=P2b chB=P4 chC=P3 paper=holes remount=1: double 3/3 | gap ms 217 (203-225) | ringing died after ms - | tap1 first A3 B0 C0, lag A->B us 320 (290-332) | tap2 first A3 B0 C0, lag A->B us 188 (182-326)
