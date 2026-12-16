# T082 frame_farnell_knuckle

- date: 2026-12-10 12:54
- setup: C16
- command: `py tap.py frame_farnell_knuckle angle=0 dist=12 tool=knuckle side=10 chA=F1 chB=F3 chC=F2 load=frame500:5 angle=60 dist=12 tool=knuckle side=10 chA=F1 chB=F3 chC=F2 load=frame500:5 angle=120 dist=12 tool=knuckle side=10 chA=F1 chB=F3 chC=F2 load=frame500:5 angle=180 dist=12 tool=knuckle side=10 chA=F1 chB=F3 chC=F2 load=frame500:5 angle=240 dist=12 tool=knuckle side=10 chA=F1 chB=F3 chC=F2 load=frame500:5 angle=300 dist=12 tool=knuckle side=10 chA=F1 chB=F3 chC=F2 load=frame500:5 --double --thr 40 --config C16`
- mode: double tap (one ARMED = one double tap); discs used: ABC
- blocks: angle=0 dist=12 tool=knuckle side=10 chA=F1 chB=F3 chC=F2 load=frame500 x5; angle=60 dist=12 tool=knuckle side=10 chA=F1 chB=F3 chC=F2 load=frame500 x5; angle=120 dist=12 tool=knuckle side=10 chA=F1 chB=F3 chC=F2 load=frame500 x5; angle=180 dist=12 tool=knuckle side=10 chA=F1 chB=F3 chC=F2 load=frame500 x5; angle=240 dist=12 tool=knuckle side=10 chA=F1 chB=F3 chC=F2 load=frame500 x5; angle=300 dist=12 tool=knuckle side=10 chA=F1 chB=F3 chC=F2 load=frame500 x5
- capture: 166.7 kS/s per disc, snapshots pre 10 / post 15 ms around each tap; trigger on fast rises (sample minus the mean of the previous 2 ms) above 40 mV for 3 samples in a row
- double tap: 2nd tap 100-400 ms after tap 1; ringing 'died' once every disc < 50 % of the trigger for 5 ms (report only); envelope 450 ms
- code: files-2007aa8a93 | cap-1.7a fs=500000 ring=30000 | 3.4.0; MicroPython v1.29.0 on 2026-08-24 | Pico heap free 73 KB

## Summary (automatic)
- 30 events, 30 double taps detected (2nd tap 100-400 ms after tap 1, fast-rise trigger 40 mV)  | discs used: ABC
- Pico processing lag (max per event) ms 11 (11-11)  [overrun above 51 ms]
- angle=0 dist=12 tool=knuckle side=10 chA=F1 chB=F3 chC=F2 load=frame500: double 5/5 | gap ms 234 (214-250) | ringing died after ms 170 (104-182) | tap1 first A5 B0 C0, lag A->B us 320 (308-368) | tap2 first A5 B0 C0, lag A->B us 350 (314-362)
- angle=60 dist=12 tool=knuckle side=10 chA=F1 chB=F3 chC=F2 load=frame500: double 5/5 | gap ms 253 (241-269) | ringing died after ms 148 (137-235) | tap1 first A0 B5 C0, lag A->B us -298 (-322--292) | tap2 first A0 B5 C0, lag A->B us -340 (-364--304)
- angle=120 dist=12 tool=knuckle side=10 chA=F1 chB=F3 chC=F2 load=frame500: double 5/5 | gap ms 256 (255-262) | ringing died after ms 160 (134-225) | tap1 first A0 B5 C0, lag A->B us -568 (-592--556) | tap2 first A0 B5 C0, lag A->B us -574 (-616--550)
- angle=180 dist=12 tool=knuckle side=10 chA=F1 chB=F3 chC=F2 load=frame500: double 5/5 | gap ms 251 (242-276) | ringing died after ms 150 (112-240) | tap1 first A0 B5 C0, lag A->B us -232 (-256--226) | tap2 first A0 B5 C0, lag A->B us -244 (-310--196)
- angle=240 dist=12 tool=knuckle side=10 chA=F1 chB=F3 chC=F2 load=frame500: double 5/5 | gap ms 260 (254-270) | ringing died after ms 169 (143-234) | tap1 first A1 B4 C0, lag A->B us -244 (-274-14) | tap2 first A0 B5 C0, lag A->B us -334 (-376--142)
- angle=300 dist=12 tool=knuckle side=10 chA=F1 chB=F3 chC=F2 load=frame500: double 5/5 | gap ms 260 (247-278) | ringing died after ms 174 (139-214) | tap1 first A0 B0 C5, lag A->B us 104 (-202-134) | tap2 first A0 B0 C5, lag A->B us -58 (-196-122)
