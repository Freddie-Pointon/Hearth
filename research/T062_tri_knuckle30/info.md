# T062 tri_knuckle30

- date: 2026-12-06 17:16
- setup: C11
- command: `py tap.py tri_knuckle30 --double --sweep 30 --taps 3 --dist 12 --tool knuckle --tags side=10 chA=P2b chB=P4 chC=P3 paper=holes --thr 40 --config C11`
- mode: double tap (one ARMED = one double tap); discs used: ABC
- blocks: angle=0 dist=12 tool=knuckle side=10 chA=P2b chB=P4 chC=P3 paper=holes x3; angle=30 dist=12 tool=knuckle side=10 chA=P2b chB=P4 chC=P3 paper=holes x3; angle=60 dist=12 tool=knuckle side=10 chA=P2b chB=P4 chC=P3 paper=holes x3; angle=90 dist=12 tool=knuckle side=10 chA=P2b chB=P4 chC=P3 paper=holes x3; angle=120 dist=12 tool=knuckle side=10 chA=P2b chB=P4 chC=P3 paper=holes x3; angle=150 dist=12 tool=knuckle side=10 chA=P2b chB=P4 chC=P3 paper=holes x3; angle=180 dist=12 tool=knuckle side=10 chA=P2b chB=P4 chC=P3 paper=holes x3; angle=210 dist=12 tool=knuckle side=10 chA=P2b chB=P4 chC=P3 paper=holes x3; angle=240 dist=12 tool=knuckle side=10 chA=P2b chB=P4 chC=P3 paper=holes x3; angle=270 dist=12 tool=knuckle side=10 chA=P2b chB=P4 chC=P3 paper=holes x3; angle=300 dist=12 tool=knuckle side=10 chA=P2b chB=P4 chC=P3 paper=holes x3; angle=330 dist=12 tool=knuckle side=10 chA=P2b chB=P4 chC=P3 paper=holes x3
- capture: 166.7 kS/s per disc, snapshots pre 10 / post 15 ms around each tap; trigger on fast rises (sample minus the mean of the previous 2 ms) above 40 mV for 3 samples in a row
- double tap: 2nd tap 100-400 ms after tap 1; ringing 'died' once every disc < 50 % of the trigger for 5 ms (report only); envelope 450 ms
- code: files-f87f0fd98e | cap-1.4 fs=500000 ring=30000 | 3.4.0; MicroPython v1.29.0 on 2026-08-24 | Pico heap free 147 KB

## Summary (automatic)
- 36 events, 34 double taps detected (2nd tap 100-400 ms after tap 1, fast-rise trigger 40 mV)  | discs used: ABC
- Pico processing lag (max per event) ms 11 (11-11)  [overrun above 51 ms]
- angle=0 dist=12 tool=knuckle side=10 chA=P2b chB=P4 chC=P3 paper=holes: double 2/3 | gap ms 208 (196-221) | ringing died after ms 276 | tap1 first A0 B2 C1, lag A->B us -850 (-1252-284) | tap2 first A0 B2 C0, lag A->B us -394 (-394--394)
- angle=30 dist=12 tool=knuckle side=10 chA=P2b chB=P4 chC=P3 paper=holes: double 3/3 | gap ms 198 (188-210) | ringing died after ms 402 | tap1 first A1 B1 C1, lag A->B us -82 (-1564-302) | tap2 first A0 B3 C0, lag A->B us -1036 (-1192--82)
- angle=60 dist=12 tool=knuckle side=10 chA=P2b chB=P4 chC=P3 paper=holes: double 3/3 | gap ms 197 (186-214) | ringing died after ms 189 (170-410) | tap1 first A0 B3 C0, lag A->B us -208 (-898--70) | tap2 first A0 B3 C0, lag A->B us -1054 (-2032--862)
- angle=90 dist=12 tool=knuckle side=10 chA=P2b chB=P4 chC=P3 paper=holes: double 3/3 | gap ms 221 (204-226) | ringing died after ms 133 (124-183) | tap1 first A0 B3 C0, lag A->B us -562 (-598--538) | tap2 first A0 B3 C0, lag A->B us -1318 (-1522--1234)
- angle=120 dist=12 tool=knuckle side=10 chA=P2b chB=P4 chC=P3 paper=holes: double 3/3 | gap ms 224 (215-234) | ringing died after ms 200 (180-221) | tap1 first A0 B3 C0, lag A->B us -628 (-658--610) | tap2 first A0 B3 C0, lag A->B us -1480 (-1636--718)
- angle=150 dist=12 tool=knuckle side=10 chA=P2b chB=P4 chC=P3 paper=holes: double 3/3 | gap ms 210 (102-234) | ringing died after ms 390 (221-391) | tap1 first A0 B3 C0, lag A->B us -640 (-748--610) | tap2 first A0 B2 C0, lag A->B us -1531 (-1552--1510)
- angle=180 dist=12 tool=knuckle side=10 chA=P2b chB=P4 chC=P3 paper=holes: double 3/3 | gap ms 199 (196-232) | ringing died after ms 198 (138-199) | tap1 first A0 B3 C0, lag A->B us -526 (-1270--514) | tap2 first A0 B3 C0, lag A->B us -1420 (-2098--1288)
- angle=210 dist=12 tool=knuckle side=10 chA=P2b chB=P4 chC=P3 paper=holes: double 3/3 | gap ms 214 (209-238) | ringing died after ms 137 (126-178) | tap1 first A0 B0 C3, lag A->B us -736 (-796--310) | tap2 first A0 B1 C2, lag A->B us -1438 (-1474--1024)
- angle=240 dist=12 tool=knuckle side=10 chA=P2b chB=P4 chC=P3 paper=holes: double 2/3 | gap ms 222 (208-236) | ringing died after ms 156 (75-167) | tap1 first A0 B0 C2, lag A->B us -151 (-190--112) | tap2 first A0 B0 C2, lag A->B us -223 (-274--172)
- angle=270 dist=12 tool=knuckle side=10 chA=P2b chB=P4 chC=P3 paper=holes: double 3/3 | gap ms 223 (219-225) | ringing died after ms 182 (129-190) | tap1 first A0 B1 C2, lag A->B us -466 (-502--442) | tap2 first A0 B2 C1, lag A->B us -478 (-514--430)
- angle=300 dist=12 tool=knuckle side=10 chA=P2b chB=P4 chC=P3 paper=holes: double 3/3 | gap ms 231 (229-240) | ringing died after ms 184 (129-198) | tap1 first A0 B3 C0, lag A->B us -622 (-718--586) | tap2 first A0 B3 C0, lag A->B us -472 (-478--466)
- angle=330 dist=12 tool=knuckle side=10 chA=P2b chB=P4 chC=P3 paper=holes: double 3/3 | gap ms 241 (224-254) | ringing died after ms 173 (130-425) | tap1 first A0 B3 C0, lag A->B us -424 (-478--400) | tap2 first A0 B3 C0, lag A->B us -400 (-640--346)
