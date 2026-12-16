# T059 tri_double30

- date: 2026-12-06 15:17
- setup: C11
- command: `py tap.py tri_double30 --double --sweep 30 --taps 3 --dist 12 --tool pen_hand --tags side=10 chA=P2b chB=P4 chC=P3 paper=holes --thr 40 --config C11`
- mode: double tap (one ARMED = one double tap); discs used: ABC
- blocks: angle=0 dist=12 tool=pen_hand side=10 chA=P2b chB=P4 chC=P3 paper=holes x3; angle=30 dist=12 tool=pen_hand side=10 chA=P2b chB=P4 chC=P3 paper=holes x3; angle=60 dist=12 tool=pen_hand side=10 chA=P2b chB=P4 chC=P3 paper=holes x3; angle=90 dist=12 tool=pen_hand side=10 chA=P2b chB=P4 chC=P3 paper=holes x3; angle=120 dist=12 tool=pen_hand side=10 chA=P2b chB=P4 chC=P3 paper=holes x3; angle=150 dist=12 tool=pen_hand side=10 chA=P2b chB=P4 chC=P3 paper=holes x3; angle=180 dist=12 tool=pen_hand side=10 chA=P2b chB=P4 chC=P3 paper=holes x3; angle=210 dist=12 tool=pen_hand side=10 chA=P2b chB=P4 chC=P3 paper=holes x3; angle=240 dist=12 tool=pen_hand side=10 chA=P2b chB=P4 chC=P3 paper=holes x3; angle=270 dist=12 tool=pen_hand side=10 chA=P2b chB=P4 chC=P3 paper=holes x3; angle=300 dist=12 tool=pen_hand side=10 chA=P2b chB=P4 chC=P3 paper=holes x3; angle=330 dist=12 tool=pen_hand side=10 chA=P2b chB=P4 chC=P3 paper=holes x3
- capture: 166.7 kS/s per disc, snapshots pre 10 / post 15 ms around each tap; trigger on fast rises (sample minus the mean of the previous 2 ms) above 40 mV for 3 samples in a row
- double tap: 2nd tap 100-400 ms after tap 1; ringing 'died' once every disc < 50 % of the trigger for 5 ms (report only); envelope 450 ms
- code: files-f87f0fd98e | cap-1.4 fs=500000 ring=30000 | 3.4.0; MicroPython v1.29.0 on 2026-08-24 | Pico heap free 147 KB

## Summary (automatic)
- 36 events, 36 double taps detected (2nd tap 100-400 ms after tap 1, fast-rise trigger 40 mV)  | discs used: ABC
- Pico processing lag (max per event) ms 11 (11-11)  [overrun above 51 ms]
- angle=0 dist=12 tool=pen_hand side=10 chA=P2b chB=P4 chC=P3 paper=holes: double 3/3 | gap ms 237 (220-273) | ringing died after ms 75 (73-174) | tap1 first A3 B0 C0, lag A->B us 140 (134-140) | tap2 first A3 B0 C0, lag A->B us 140 (140-140)
- angle=30 dist=12 tool=pen_hand side=10 chA=P2b chB=P4 chC=P3 paper=holes: double 3/3 | gap ms 232 (228-239) | ringing died after ms 78 (72-84) | tap1 first A3 B0 C0, lag A->B us 68 (56-74) | tap2 first A3 B0 C0, lag A->B us 26 (20-56)
- angle=60 dist=12 tool=pen_hand side=10 chA=P2b chB=P4 chC=P3 paper=holes: double 3/3 | gap ms 252 (238-256) | ringing died after ms 76 (75-77) | tap1 first A0 B3 C0, lag A->B us -58 (-70--58) | tap2 first A0 B3 C0, lag A->B us -58 (-64--58)
- angle=90 dist=12 tool=pen_hand side=10 chA=P2b chB=P4 chC=P3 paper=holes: double 3/3 | gap ms 263 (258-282) | ringing died after ms 74 (70-76) | tap1 first A0 B3 C0, lag A->B us -100 (-100--100) | tap2 first A0 B3 C0, lag A->B us -112 (-112--112)
- angle=120 dist=12 tool=pen_hand side=10 chA=P2b chB=P4 chC=P3 paper=holes: double 3/3 | gap ms 192 (188-248) | ringing died after ms 65 (65-70) | tap1 first A0 B3 C0, lag A->B us -160 (-160--154) | tap2 first A0 B3 C0, lag A->B us -166 (-166--154)
- angle=150 dist=12 tool=pen_hand side=10 chA=P2b chB=P4 chC=P3 paper=holes: double 3/3 | gap ms 237 (166-241) | ringing died after ms 61 (61-66) | tap1 first A0 B3 C0, lag A->B us -154 (-160--76) | tap2 first A0 B3 C0, lag A->B us -166 (-172--166)
- angle=180 dist=12 tool=pen_hand side=10 chA=P2b chB=P4 chC=P3 paper=holes: double 3/3 | gap ms 254 (236-285) | ringing died after ms 62 (50-66) | tap1 first A0 B3 C0, lag A->B us -118 (-118--112) | tap2 first A0 B3 C0, lag A->B us -124 (-130--118)
- angle=210 dist=12 tool=pen_hand side=10 chA=P2b chB=P4 chC=P3 paper=holes: double 3/3 | gap ms 228 (218-237) | ringing died after ms 68 (68-69) | tap1 first A0 B0 C3, lag A->B us -4 (-4-2) | tap2 first A0 B0 C3, lag A->B us -10 (-28--4)
- angle=240 dist=12 tool=pen_hand side=10 chA=P2b chB=P4 chC=P3 paper=holes: double 3/3 | gap ms 231 (213-252) | ringing died after ms 73 (58-73) | tap1 first A0 B0 C3, lag A->B us -4 (-10-50) | tap2 first A0 B0 C3, lag A->B us 2 (-10-2)
- angle=270 dist=12 tool=pen_hand side=10 chA=P2b chB=P4 chC=P3 paper=holes: double 3/3 | gap ms 224 (207-260) | ringing died after ms 59 (57-59) | tap1 first A0 B0 C3, lag A->B us 2 (2-8) | tap2 first A0 B0 C3, lag A->B us 14 (-16-62)
- angle=300 dist=12 tool=pen_hand side=10 chA=P2b chB=P4 chC=P3 paper=holes: double 3/3 | gap ms 247 (231-249) | ringing died after ms 60 (56-74) | tap1 first A0 B0 C3, lag A->B us 44 (44-50) | tap2 first A0 B0 C3, lag A->B us 50 (-70-50)
- angle=330 dist=12 tool=pen_hand side=10 chA=P2b chB=P4 chC=P3 paper=holes: double 3/3 | gap ms 240 (234-270) | ringing died after ms 76 (73-88) | tap1 first A3 B0 C0, lag A->B us 110 (110-128) | tap2 first A3 B0 C0, lag A->B us 116 (110-128)
