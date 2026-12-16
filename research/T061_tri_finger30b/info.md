# T061 tri_finger30b

- date: 2026-12-06 17:11
- setup: C11
- command: `py tap.py tri_finger30b --double --sweep 30 --taps 3 --dist 12 --tool finger --tags side=10 chA=P2b chB=P4 chC=P3 paper=holes --thr 30 --config C11`
- mode: double tap (one ARMED = one double tap); discs used: ABC
- blocks: angle=0 dist=12 tool=finger side=10 chA=P2b chB=P4 chC=P3 paper=holes x3; angle=30 dist=12 tool=finger side=10 chA=P2b chB=P4 chC=P3 paper=holes x3; angle=60 dist=12 tool=finger side=10 chA=P2b chB=P4 chC=P3 paper=holes x3; angle=90 dist=12 tool=finger side=10 chA=P2b chB=P4 chC=P3 paper=holes x3; angle=120 dist=12 tool=finger side=10 chA=P2b chB=P4 chC=P3 paper=holes x3; angle=150 dist=12 tool=finger side=10 chA=P2b chB=P4 chC=P3 paper=holes x3; angle=180 dist=12 tool=finger side=10 chA=P2b chB=P4 chC=P3 paper=holes x3; angle=210 dist=12 tool=finger side=10 chA=P2b chB=P4 chC=P3 paper=holes x3; angle=240 dist=12 tool=finger side=10 chA=P2b chB=P4 chC=P3 paper=holes x3; angle=270 dist=12 tool=finger side=10 chA=P2b chB=P4 chC=P3 paper=holes x3; angle=300 dist=12 tool=finger side=10 chA=P2b chB=P4 chC=P3 paper=holes x3; angle=330 dist=12 tool=finger side=10 chA=P2b chB=P4 chC=P3 paper=holes x3
- capture: 166.7 kS/s per disc, snapshots pre 10 / post 15 ms around each tap; trigger on fast rises (sample minus the mean of the previous 2 ms) above 30 mV for 3 samples in a row
- double tap: 2nd tap 100-400 ms after tap 1; ringing 'died' once every disc < 50 % of the trigger for 5 ms (report only); envelope 450 ms
- code: files-f87f0fd98e | cap-1.4 fs=500000 ring=30000 | 3.4.0; MicroPython v1.29.0 on 2026-08-24 | Pico heap free 147 KB

## Summary (automatic)
- 36 events, 35 double taps detected (2nd tap 100-400 ms after tap 1, fast-rise trigger 30 mV)  | discs used: ABC
- Pico processing lag (max per event) ms 11 (11-18)  [overrun above 51 ms]
- angle=0 dist=12 tool=finger side=10 chA=P2b chB=P4 chC=P3 paper=holes: double 3/3 | gap ms 209 (180-215) | ringing died after ms - | tap1 first A0 B3 C0, lag A->B us -442 (-514--442) | tap2 first A0 B3 C0, lag A->B us -2044 (-2602--676)
- angle=30 dist=12 tool=finger side=10 chA=P2b chB=P4 chC=P3 paper=holes: double 3/3 | gap ms 226 (207-228) | ringing died after ms - | tap1 first A0 B3 C0, lag A->B us -1456 (-1666--1432) | tap2 first A0 B3 C0, lag A->B us -1474 (-1522--1426)
- angle=60 dist=12 tool=finger side=10 chA=P2b chB=P4 chC=P3 paper=holes: double 2/3 | gap ms 225 (225-226) | ringing died after ms 188 (165-210) | tap1 first A0 B2 C0, lag A->B us -2527 (-2596--2458) | tap2 first A0 B2 C0, lag A->B us -2545 (-2578--2512)
- angle=90 dist=12 tool=finger side=10 chA=P2b chB=P4 chC=P3 paper=holes: double 3/3 | gap ms 220 (216-241) | ringing died after ms 136 (122-151) | tap1 first A0 B3 C0, lag A->B us -3130 (-3472--2038) | tap2 first A0 B3 C0, lag A->B us -3226 (-3358--2998)
- angle=120 dist=12 tool=finger side=10 chA=P2b chB=P4 chC=P3 paper=holes: double 3/3 | gap ms 223 (219-228) | ringing died after ms 272 (166-379) | tap1 first A0 B3 C0, lag A->B us -3316 (-3520--3190) | tap2 first A0 B3 C0, lag A->B us -4030 (-4216--3706)
- angle=150 dist=12 tool=finger side=10 chA=P2b chB=P4 chC=P3 paper=holes: double 3/3 | gap ms 236 (234-240) | ringing died after ms 131 (130-191) | tap1 first A0 B3 C0, lag A->B us -3328 (-3430--3034) | tap2 first A0 B3 C0, lag A->B us -6202 (-11704--3700)
- angle=180 dist=12 tool=finger side=10 chA=P2b chB=P4 chC=P3 paper=holes: double 3/3 | gap ms 222 (102-230) | ringing died after ms 191 | tap1 first A0 B3 C0, lag A->B us -2686 (-2746--2554) | tap2 first A0 B2 C0, lag A->B us -2593 (-2650--2536)
- angle=210 dist=12 tool=finger side=10 chA=P2b chB=P4 chC=P3 paper=holes: double 3/3 | gap ms 229 (207-237) | ringing died after ms 188 (186-189) | tap1 first A0 B0 C3, lag A->B us -1726 (-1888--1708) | tap2 first A0 B3 C0, lag A->B us -1978 (-2092--1876)
- angle=240 dist=12 tool=finger side=10 chA=P2b chB=P4 chC=P3 paper=holes: double 3/3 | gap ms 246 (241-259) | ringing died after ms 260 (129-390) | tap1 first A0 B0 C3, lag A->B us -1048 (-1120--1030) | tap2 first A0 B3 C0, lag A->B us -1318 (-1420--1096)
- angle=270 dist=12 tool=finger side=10 chA=P2b chB=P4 chC=P3 paper=holes: double 3/3 | gap ms 240 (232-245) | ringing died after ms 158 (100-408) | tap1 first A0 B0 C3, lag A->B us -286 (-370--226) | tap2 first A0 B2 C1, lag A->B us -280 (-598--112)
- angle=300 dist=12 tool=finger side=10 chA=P2b chB=P4 chC=P3 paper=holes: double 3/3 | gap ms 252 (252-275) | ringing died after ms 156 (148-349) | tap1 first A0 B0 C3, lag A->B us 104 (50-152) | tap2 first A0 B0 C3, lag A->B us -124 (-202-116)
- angle=330 dist=12 tool=finger side=10 chA=P2b chB=P4 chC=P3 paper=holes: double 3/3 | gap ms 254 (240-256) | ringing died after ms 153 (153-164) | tap1 first A0 B1 C2, lag A->B us -58 (-208-182) | tap2 first A0 B3 C0, lag A->B us -310 (-562--172)
