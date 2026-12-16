# T063 tri_knuckle30b

- date: 2026-12-06 17:22
- setup: C11
- command: `py tap.py tri_knuckle30b --double --sweep 30 --taps 3 --dist 12 --tool knuckle --tags side=10 chA=P2b chB=P4 chC=P3 paper=holes --thr 40 --config C11`
- mode: double tap (one ARMED = one double tap); discs used: ABC
- blocks: angle=0 dist=12 tool=knuckle side=10 chA=P2b chB=P4 chC=P3 paper=holes x3; angle=30 dist=12 tool=knuckle side=10 chA=P2b chB=P4 chC=P3 paper=holes x3; angle=60 dist=12 tool=knuckle side=10 chA=P2b chB=P4 chC=P3 paper=holes x3; angle=90 dist=12 tool=knuckle side=10 chA=P2b chB=P4 chC=P3 paper=holes x3; angle=120 dist=12 tool=knuckle side=10 chA=P2b chB=P4 chC=P3 paper=holes x3; angle=150 dist=12 tool=knuckle side=10 chA=P2b chB=P4 chC=P3 paper=holes x3; angle=180 dist=12 tool=knuckle side=10 chA=P2b chB=P4 chC=P3 paper=holes x3; angle=210 dist=12 tool=knuckle side=10 chA=P2b chB=P4 chC=P3 paper=holes x3; angle=240 dist=12 tool=knuckle side=10 chA=P2b chB=P4 chC=P3 paper=holes x3; angle=270 dist=12 tool=knuckle side=10 chA=P2b chB=P4 chC=P3 paper=holes x3; angle=300 dist=12 tool=knuckle side=10 chA=P2b chB=P4 chC=P3 paper=holes x3; angle=330 dist=12 tool=knuckle side=10 chA=P2b chB=P4 chC=P3 paper=holes x3
- capture: 166.7 kS/s per disc, snapshots pre 10 / post 15 ms around each tap; trigger on fast rises (sample minus the mean of the previous 2 ms) above 40 mV for 3 samples in a row
- double tap: 2nd tap 100-400 ms after tap 1; ringing 'died' once every disc < 50 % of the trigger for 5 ms (report only); envelope 450 ms
- code: files-f87f0fd98e | cap-1.4 fs=500000 ring=30000 | 3.4.0; MicroPython v1.29.0 on 2026-08-24 | Pico heap free 147 KB

## Summary (automatic)
- 36 events, 36 double taps detected (2nd tap 100-400 ms after tap 1, fast-rise trigger 40 mV)  | discs used: ABC
- Pico processing lag (max per event) ms 11 (11-18)  [overrun above 51 ms]
- angle=0 dist=12 tool=knuckle side=10 chA=P2b chB=P4 chC=P3 paper=holes: double 3/3 | gap ms 210 (210-232) | ringing died after ms 200 (169-203) | tap1 first A0 B0 C3, lag A->B us 104 (-136-254) | tap2 first A0 B1 C2, lag A->B us 290 (-64-326)
- angle=30 dist=12 tool=knuckle side=10 chA=P2b chB=P4 chC=P3 paper=holes: double 3/3 | gap ms 224 (206-241) | ringing died after ms 171 (170-202) | tap1 first A0 B1 C2, lag A->B us -184 (-226--166) | tap2 first A0 B3 C0, lag A->B us -196 (-1456--130)
- angle=60 dist=12 tool=knuckle side=10 chA=P2b chB=P4 chC=P3 paper=holes: double 3/3 | gap ms 232 (228-235) | ringing died after ms 170 (131-170) | tap1 first A0 B3 C0, lag A->B us -190 (-868--136) | tap2 first A0 B3 C0, lag A->B us -910 (-916--880)
- angle=90 dist=12 tool=knuckle side=10 chA=P2b chB=P4 chC=P3 paper=holes: double 3/3 | gap ms 235 (234-237) | ringing died after ms 133 (133-134) | tap1 first A0 B3 C0, lag A->B us -520 (-700--478) | tap2 first A0 B3 C0, lag A->B us -1276 (-1360--652)
- angle=120 dist=12 tool=knuckle side=10 chA=P2b chB=P4 chC=P3 paper=holes: double 3/3 | gap ms 228 (223-238) | ringing died after ms 133 (120-178) | tap1 first A0 B3 C0, lag A->B us -796 (-952--718) | tap2 first A0 B3 C0, lag A->B us -1522 (-1570--1354)
- angle=150 dist=12 tool=knuckle side=10 chA=P2b chB=P4 chC=P3 paper=holes: double 3/3 | gap ms 235 (230-236) | ringing died after ms 186 (178-186) | tap1 first A0 B3 C0, lag A->B us -766 (-1240--730) | tap2 first A0 B3 C0, lag A->B us -1630 (-1708--1498)
- angle=180 dist=12 tool=knuckle side=10 chA=P2b chB=P4 chC=P3 paper=holes: double 3/3 | gap ms 101 (101-102) | ringing died after ms 178 (178-191) | tap1 first A0 B3 C0, lag A->B us -898 (-928--694)
- angle=210 dist=12 tool=knuckle side=10 chA=P2b chB=P4 chC=P3 paper=holes: double 3/3 | gap ms 229 (224-248) | ringing died after ms 172 (128-177) | tap1 first A0 B0 C3, lag A->B us -358 (-1066--274) | tap2 first A0 B0 C3, lag A->B us -1084 (-1504--988)
- angle=240 dist=12 tool=knuckle side=10 chA=P2b chB=P4 chC=P3 paper=holes: double 3/3 | gap ms 215 (206-365) | ringing died after ms 97 (74-137) | tap1 first A0 B1 C2, lag A->B us -670 (-934--406) | tap2 first A0 B0 C3, lag A->B us -478 (-502--262)
- angle=270 dist=12 tool=knuckle side=10 chA=P2b chB=P4 chC=P3 paper=holes: double 3/3 | gap ms 238 (228-249) | ringing died after ms 83 (71-170) | tap1 first A0 B1 C2, lag A->B us -592 (-616--580) | tap2 first A0 B2 C1, lag A->B us -586 (-622--502)
- angle=300 dist=12 tool=knuckle side=10 chA=P2b chB=P4 chC=P3 paper=holes: double 3/3 | gap ms 249 (248-252) | ringing died after ms 173 (130-173) | tap1 first A0 B3 C0, lag A->B us -610 (-610--508) | tap2 first A0 B3 C0, lag A->B us -766 (-820--586)
- angle=330 dist=12 tool=knuckle side=10 chA=P2b chB=P4 chC=P3 paper=holes: double 3/3 | gap ms 243 (213-259) | ringing died after ms 151 (129-173) | tap1 first A0 B1 C1, lag A->B us -286 (-478--94) | tap2 first A0 B3 C0, lag A->B us -748 (-796--490)
