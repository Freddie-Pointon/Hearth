# T071 remount_knuckle

- date: 2026-12-07 12:05
- setup: C13
- command: `py tap.py remount_knuckle --double --sweep 30 --taps 3 --dist 12 --tool knuckle --tags side=10 chA=P2b chB=P4 chC=P3 paper=holes remount=1 --thr 40 --config C13`
- mode: double tap (one ARMED = one double tap); discs used: ABC
- blocks: angle=0 dist=12 tool=knuckle side=10 chA=P2b chB=P4 chC=P3 paper=holes remount=1 x3; angle=30 dist=12 tool=knuckle side=10 chA=P2b chB=P4 chC=P3 paper=holes remount=1 x3; angle=60 dist=12 tool=knuckle side=10 chA=P2b chB=P4 chC=P3 paper=holes remount=1 x3; angle=90 dist=12 tool=knuckle side=10 chA=P2b chB=P4 chC=P3 paper=holes remount=1 x3; angle=120 dist=12 tool=knuckle side=10 chA=P2b chB=P4 chC=P3 paper=holes remount=1 x3; angle=150 dist=12 tool=knuckle side=10 chA=P2b chB=P4 chC=P3 paper=holes remount=1 x3; angle=180 dist=12 tool=knuckle side=10 chA=P2b chB=P4 chC=P3 paper=holes remount=1 x3; angle=210 dist=12 tool=knuckle side=10 chA=P2b chB=P4 chC=P3 paper=holes remount=1 x3; angle=240 dist=12 tool=knuckle side=10 chA=P2b chB=P4 chC=P3 paper=holes remount=1 x3; angle=270 dist=12 tool=knuckle side=10 chA=P2b chB=P4 chC=P3 paper=holes remount=1 x3; angle=300 dist=12 tool=knuckle side=10 chA=P2b chB=P4 chC=P3 paper=holes remount=1 x3; angle=330 dist=12 tool=knuckle side=10 chA=P2b chB=P4 chC=P3 paper=holes remount=1 x3
- capture: 166.7 kS/s per disc, snapshots pre 10 / post 15 ms around each tap; trigger on fast rises (sample minus the mean of the previous 2 ms) above 40 mV for 3 samples in a row
- double tap: 2nd tap 100-400 ms after tap 1; ringing 'died' once every disc < 50 % of the trigger for 5 ms (report only); envelope 450 ms
- code: files-78655f14f6 | cap-1.7a fs=500000 ring=30000 | 3.4.0; MicroPython v1.29.0 on 2026-08-24 | Pico heap free 73 KB

## Summary (automatic)
- 36 events, 29 double taps detected (2nd tap 100-400 ms after tap 1, fast-rise trigger 40 mV)  | discs used: ABC
- Pico processing lag (max per event) ms 11 (11-18)  [overrun above 51 ms]
- angle=0 dist=12 tool=knuckle side=10 chA=P2b chB=P4 chC=P3 paper=holes remount=1: double 3/3 | gap ms 224 (208-232) | ringing died after ms 188 (157-204) | tap1 first A3 B0 C0, lag A->B us 362 (356-368) | tap2 first A3 B0 C0, lag A->B us 380 (296-392)
- angle=30 dist=12 tool=knuckle side=10 chA=P2b chB=P4 chC=P3 paper=holes remount=1: double 3/3 | gap ms 227 (224-261) | ringing died after ms 189 (152-189) | tap1 first A3 B0 C0, lag A->B us 296 (254-326) | tap2 first A3 B0 C0, lag A->B us 248 (248-314)
- angle=60 dist=12 tool=knuckle side=10 chA=P2b chB=P4 chC=P3 paper=holes remount=1: double 3/3 | gap ms 225 (211-225) | ringing died after ms 329 (315-343) | tap1 first A3 B0 C0, lag A->B us 212 (116-260) | tap2 first A3 B0 C0, lag A->B us 224 (92-284)
- angle=90 dist=12 tool=knuckle side=10 chA=P2b chB=P4 chC=P3 paper=holes remount=1: double 3/3 | gap ms 236 (228-257) | ringing died after ms 346 (152-448) | tap1 first A0 B3 C0, lag A->B us -826 (-838--730) | tap2 first A0 B3 C0, lag A->B us -772 (-796--754)
- angle=120 dist=12 tool=knuckle side=10 chA=P2b chB=P4 chC=P3 paper=holes remount=1: double 2/3 | gap ms 235 (233-236) | ringing died after ms 210 (189-231) | tap1 first A0 B3 C0, lag A->B us -556 (-1108--514) | tap2 first A0 B2 C0, lag A->B us -1138 (-1162--1114)
- angle=150 dist=12 tool=knuckle side=10 chA=P2b chB=P4 chC=P3 paper=holes remount=1: double 3/3 | gap ms 225 (221-238) | ringing died after ms 153 | tap1 first A0 B2 C0, lag A->B us -472 (-496--448) | tap2 first A0 B3 C0, lag A->B us -1168 (-1174--460)
- angle=180 dist=12 tool=knuckle side=10 chA=P2b chB=P4 chC=P3 paper=holes remount=1: double 1/3 | gap ms 237 | ringing died after ms 166 (145-187) | tap1 first A0 B2 C1, lag A->B us -418 (-472--370) | tap2 first A0 B1 C0, lag A->B us -388
- angle=210 dist=12 tool=knuckle side=10 chA=P2b chB=P4 chC=P3 paper=holes remount=1: double 1/3 | gap ms 225 | ringing died after ms 151 | tap1 first A0 B1 C1, lag A->B us -280 (-286--274) | tap2 first A0 B1 C0, lag A->B us -430
- angle=240 dist=12 tool=knuckle side=10 chA=P2b chB=P4 chC=P3 paper=holes remount=1: double 3/3 | gap ms 251 (222-258) | ringing died after ms 162 | tap1 first A0 B0 C3, lag A->B us -400 (-484--394) | tap2 first A0 B0 C3, lag A->B us -460 (-568--322)
- angle=270 dist=12 tool=knuckle side=10 chA=P2b chB=P4 chC=P3 paper=holes remount=1: double 3/3 | gap ms 246 (233-260) | ringing died after ms 158 (150-218) | tap1 first A2 B0 C1, lag A->B us 272 (92-614) | tap2 first A2 B0 C1, lag A->B us 260 (230-584)
- angle=300 dist=12 tool=knuckle side=10 chA=P2b chB=P4 chC=P3 paper=holes remount=1: double 2/3 | gap ms 247 (245-248) | ringing died after ms 188 (188-188) | tap1 first A3 B0 C0, lag A->B us 314 (248-362) | tap2 first A2 B0 C0, lag A->B us 293 (284-302)
- angle=330 dist=12 tool=knuckle side=10 chA=P2b chB=P4 chC=P3 paper=holes remount=1: double 2/3 | gap ms 235 (220-251) | ringing died after ms 102 (46-119) | tap1 first A1 B0 C1, lag A->B us -79 (-448-290) | tap2 first A2 B0 C0, lag A->B us 278 (260-296)
