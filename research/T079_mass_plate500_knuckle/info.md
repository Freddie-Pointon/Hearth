# T079 mass_plate500_knuckle

- date: 2026-12-07 16:01
- setup: C15
- command: `py tap.py mass_plate500_knuckle angle=90 dist=12 tool=knuckle side=10 chA=P2b chB=P4 chC=P3 paper=holes rot=90 load=plate500:5 angle=120 dist=12 tool=knuckle side=10 chA=P2b chB=P4 chC=P3 paper=holes rot=90 load=plate500:5 angle=150 dist=12 tool=knuckle side=10 chA=P2b chB=P4 chC=P3 paper=holes rot=90 load=plate500:5 angle=240 dist=12 tool=knuckle side=10 chA=P2b chB=P4 chC=P3 paper=holes rot=90 load=plate500:5 angle=270 dist=12 tool=knuckle side=10 chA=P2b chB=P4 chC=P3 paper=holes rot=90 load=plate500:5 angle=300 dist=12 tool=knuckle side=10 chA=P2b chB=P4 chC=P3 paper=holes rot=90 load=plate500:5 --double --thr 40 --config C15`
- mode: double tap (one ARMED = one double tap); discs used: ABC
- blocks: angle=90 dist=12 tool=knuckle side=10 chA=P2b chB=P4 chC=P3 paper=holes rot=90 load=plate500 x5; angle=120 dist=12 tool=knuckle side=10 chA=P2b chB=P4 chC=P3 paper=holes rot=90 load=plate500 x5; angle=150 dist=12 tool=knuckle side=10 chA=P2b chB=P4 chC=P3 paper=holes rot=90 load=plate500 x5; angle=240 dist=12 tool=knuckle side=10 chA=P2b chB=P4 chC=P3 paper=holes rot=90 load=plate500 x5; angle=270 dist=12 tool=knuckle side=10 chA=P2b chB=P4 chC=P3 paper=holes rot=90 load=plate500 x5; angle=300 dist=12 tool=knuckle side=10 chA=P2b chB=P4 chC=P3 paper=holes rot=90 load=plate500 x5
- capture: 166.7 kS/s per disc, snapshots pre 10 / post 15 ms around each tap; trigger on fast rises (sample minus the mean of the previous 2 ms) above 40 mV for 3 samples in a row
- double tap: 2nd tap 100-400 ms after tap 1; ringing 'died' once every disc < 50 % of the trigger for 5 ms (report only); envelope 450 ms
- code: files-c90289df53 | cap-1.7a fs=500000 ring=30000 | 3.4.0; MicroPython v1.29.0 on 2026-08-24 | Pico heap free 73 KB

## Summary (automatic)
- 30 events, 27 double taps detected (2nd tap 100-400 ms after tap 1, fast-rise trigger 40 mV)  | discs used: ABC
- Pico processing lag (max per event) ms 11 (11-18)  [overrun above 51 ms]
- angle=90 dist=12 tool=knuckle side=10 chA=P2b chB=P4 chC=P3 paper=holes rot=90 load=plate500: double 5/5 | gap ms 175 (104-241) | ringing died after ms 142 (119-449) | tap1 first A0 B4 C0, lag A->B us -1570 (-2266--802) | tap2 first A0 B4 C0, lag A->B us -2422 (-3574--1876)
- angle=120 dist=12 tool=knuckle side=10 chA=P2b chB=P4 chC=P3 paper=holes rot=90 load=plate500: double 5/5 | gap ms 102 (100-104) | ringing died after ms - | tap1 first A0 B3 C0, lag A->B us -520 (-850--490)
- angle=150 dist=12 tool=knuckle side=10 chA=P2b chB=P4 chC=P3 paper=holes rot=90 load=plate500: double 4/5 | gap ms 211 (107-248) | ringing died after ms - | tap1 first A0 B5 C0, lag A->B us -598 (-1678--304) | tap2 first A0 B3 C0, lag A->B us -1444 (-2230--874)
- angle=240 dist=12 tool=knuckle side=10 chA=P2b chB=P4 chC=P3 paper=holes rot=90 load=plate500: double 3/5 | gap ms 106 (102-227) | ringing died after ms 244 (141-346) | tap1 first A0 B2 C3, lag A->B us -16 (-40--4) | tap2 first A0 B2 C0, lag A->B us -64
- angle=270 dist=12 tool=knuckle side=10 chA=P2b chB=P4 chC=P3 paper=holes rot=90 load=plate500: double 5/5 | gap ms 114 (107-115) | ringing died after ms - | tap1 first A1 B0 C4, lag A->B us 104 (-52-398)
- angle=300 dist=12 tool=knuckle side=10 chA=P2b chB=P4 chC=P3 paper=holes rot=90 load=plate500: double 5/5 | gap ms 101 (100-115) | ringing died after ms - | tap1 first A5 B0 C0, lag A->B us 326 (284-356)
