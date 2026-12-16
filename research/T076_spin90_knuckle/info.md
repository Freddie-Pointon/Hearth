# T076 spin90_knuckle

- date: 2026-12-07 12:33
- setup: C14
- command: `py tap.py spin90_knuckle --double --sweep 30 --taps 3 --dist 12 --tool knuckle --tags side=10 chA=P2b chB=P4 chC=P3 paper=holes rot=90 --thr 40 --config C14`
- mode: double tap (one ARMED = one double tap); discs used: ABC
- blocks: angle=0 dist=12 tool=knuckle side=10 chA=P2b chB=P4 chC=P3 paper=holes rot=90 x3; angle=30 dist=12 tool=knuckle side=10 chA=P2b chB=P4 chC=P3 paper=holes rot=90 x3; angle=60 dist=12 tool=knuckle side=10 chA=P2b chB=P4 chC=P3 paper=holes rot=90 x3; angle=90 dist=12 tool=knuckle side=10 chA=P2b chB=P4 chC=P3 paper=holes rot=90 x3; angle=120 dist=12 tool=knuckle side=10 chA=P2b chB=P4 chC=P3 paper=holes rot=90 x3; angle=150 dist=12 tool=knuckle side=10 chA=P2b chB=P4 chC=P3 paper=holes rot=90 x3; angle=180 dist=12 tool=knuckle side=10 chA=P2b chB=P4 chC=P3 paper=holes rot=90 x3; angle=210 dist=12 tool=knuckle side=10 chA=P2b chB=P4 chC=P3 paper=holes rot=90 x3; angle=240 dist=12 tool=knuckle side=10 chA=P2b chB=P4 chC=P3 paper=holes rot=90 x3; angle=270 dist=12 tool=knuckle side=10 chA=P2b chB=P4 chC=P3 paper=holes rot=90 x3; angle=300 dist=12 tool=knuckle side=10 chA=P2b chB=P4 chC=P3 paper=holes rot=90 x3; angle=330 dist=12 tool=knuckle side=10 chA=P2b chB=P4 chC=P3 paper=holes rot=90 x3
- capture: 166.7 kS/s per disc, snapshots pre 10 / post 15 ms around each tap; trigger on fast rises (sample minus the mean of the previous 2 ms) above 40 mV for 3 samples in a row
- double tap: 2nd tap 100-400 ms after tap 1; ringing 'died' once every disc < 50 % of the trigger for 5 ms (report only); envelope 450 ms
- code: files-78655f14f6 | cap-1.7a fs=500000 ring=30000 | 3.4.0; MicroPython v1.29.0 on 2026-08-24 | Pico heap free 73 KB

## Summary (automatic)
- 36 events, 35 double taps detected (2nd tap 100-400 ms after tap 1, fast-rise trigger 40 mV)  | discs used: ABC
- Pico processing lag (max per event) ms 11 (11-11)  [overrun above 51 ms]
- angle=0 dist=12 tool=knuckle side=10 chA=P2b chB=P4 chC=P3 paper=holes rot=90: double 3/3 | gap ms 220 (215-225) | ringing died after ms 144 (65-150) | tap1 first A3 B0 C0, lag A->B us 56 (44-62) | tap2 first A3 B0 C0, lag A->B us 746 (134-956)
- angle=30 dist=12 tool=knuckle side=10 chA=P2b chB=P4 chC=P3 paper=holes rot=90: double 3/3 | gap ms 239 (223-247) | ringing died after ms 88 (88-89) | tap1 first A2 B1 C0, lag A->B us 20 (-16-80) | tap2 first A3 B0 C0, lag A->B us 80 (38-92)
- angle=60 dist=12 tool=knuckle side=10 chA=P2b chB=P4 chC=P3 paper=holes rot=90: double 3/3 | gap ms 233 (226-237) | ringing died after ms 164 (90-164) | tap1 first A0 B3 C0, lag A->B us -52 (-52--22) | tap2 first A0 B3 C0, lag A->B us -76 (-124--52)
- angle=90 dist=12 tool=knuckle side=10 chA=P2b chB=P4 chC=P3 paper=holes rot=90: double 2/3 | gap ms 209 (203-215) | ringing died after ms 108 (92-124) | tap1 first A0 B3 C0, lag A->B us -322 (-352--298) | tap2 first A0 B2 C0, lag A->B us -328 (-352--304)
- angle=120 dist=12 tool=knuckle side=10 chA=P2b chB=P4 chC=P3 paper=holes rot=90: double 3/3 | gap ms 211 (197-222) | ringing died after ms 93 (91-94) | tap1 first A0 B3 C0, lag A->B us -394 (-412--286) | tap2 first A0 B3 C0, lag A->B us -334 (-394--214)
- angle=150 dist=12 tool=knuckle side=10 chA=P2b chB=P4 chC=P3 paper=holes rot=90: double 3/3 | gap ms 235 (223-244) | ringing died after ms 97 (96-100) | tap1 first A0 B3 C0, lag A->B us -880 (-886--844) | tap2 first A0 B2 C1, lag A->B us -352 (-748--352)
- angle=180 dist=12 tool=knuckle side=10 chA=P2b chB=P4 chC=P3 paper=holes rot=90: double 3/3 | gap ms 249 (244-252) | ringing died after ms 94 (91-125) | tap1 first A0 B2 C1, lag A->B us -382 (-436--358) | tap2 first A0 B1 C2, lag A->B us -418 (-484--292)
- angle=210 dist=12 tool=knuckle side=10 chA=P2b chB=P4 chC=P3 paper=holes rot=90: double 3/3 | gap ms 245 (244-249) | ringing died after ms 109 (101-211) | tap1 first A0 B2 C1, lag A->B us -256 (-304-188) | tap2 first A0 B1 C2, lag A->B us -214 (-448-152)
- angle=240 dist=12 tool=knuckle side=10 chA=P2b chB=P4 chC=P3 paper=holes rot=90: double 3/3 | gap ms 235 (232-251) | ringing died after ms 102 (100-126) | tap1 first A0 B2 C1, lag A->B us -106 (-160-26) | tap2 first A0 B2 C1, lag A->B us -202 (-256--88)
- angle=270 dist=12 tool=knuckle side=10 chA=P2b chB=P4 chC=P3 paper=holes rot=90: double 3/3 | gap ms 244 (227-256) | ringing died after ms 93 (53-101) | tap1 first A0 B0 C3, lag A->B us -34 (-358-62) | tap2 first A0 B0 C3, lag A->B us -100 (-118--88)
- angle=300 dist=12 tool=knuckle side=10 chA=P2b chB=P4 chC=P3 paper=holes rot=90: double 3/3 | gap ms 242 (230-267) | ringing died after ms 89 (88-92) | tap1 first A3 B0 C0, lag A->B us 260 (248-272) | tap2 first A3 B0 C0, lag A->B us 170 (140-224)
- angle=330 dist=12 tool=knuckle side=10 chA=P2b chB=P4 chC=P3 paper=holes rot=90: double 3/3 | gap ms 227 (214-251) | ringing died after ms 202 (201-206) | tap1 first A3 B0 C0, lag A->B us 230 (206-344) | tap2 first A3 B0 C0, lag A->B us 338 (236-344)
