# T085 frame_ampD_knuckle

- date: 2026-12-10 14:53
- setup: C17
- command: `py tap.py frame_ampD_knuckle angle=0 dist=12 tool=knuckle side=10 chA=F1 chB=F2 chC=F3 load=frame500:5 angle=60 dist=12 tool=knuckle side=10 chA=F1 chB=F2 chC=F3 load=frame500:5 angle=120 dist=12 tool=knuckle side=10 chA=F1 chB=F2 chC=F3 load=frame500:5 angle=180 dist=12 tool=knuckle side=10 chA=F1 chB=F2 chC=F3 load=frame500:5 angle=240 dist=12 tool=knuckle side=10 chA=F1 chB=F2 chC=F3 load=frame500:5 angle=300 dist=12 tool=knuckle side=10 chA=F1 chB=F2 chC=F3 load=frame500:5 --double --thr 40 --config C17`
- mode: double tap (one ARMED = one double tap); discs used: ABC
- blocks: angle=0 dist=12 tool=knuckle side=10 chA=F1 chB=F2 chC=F3 load=frame500 x5; angle=60 dist=12 tool=knuckle side=10 chA=F1 chB=F2 chC=F3 load=frame500 x5; angle=120 dist=12 tool=knuckle side=10 chA=F1 chB=F2 chC=F3 load=frame500 x5; angle=180 dist=12 tool=knuckle side=10 chA=F1 chB=F2 chC=F3 load=frame500 x5; angle=240 dist=12 tool=knuckle side=10 chA=F1 chB=F2 chC=F3 load=frame500 x5; angle=300 dist=12 tool=knuckle side=10 chA=F1 chB=F2 chC=F3 load=frame500 x5
- capture: 166.7 kS/s per disc, snapshots pre 10 / post 15 ms around each tap; trigger on fast rises (sample minus the mean of the previous 2 ms) above 40 mV for 3 samples in a row
- double tap: 2nd tap 100-400 ms after tap 1; ringing 'died' once every disc < 50 % of the trigger for 5 ms (report only); envelope 450 ms
- code: files-fd768c391c | cap-1.7a fs=500000 ring=30000 | 3.4.0; MicroPython v1.29.0 on 2026-08-24 | Pico heap free 73 KB

## Summary (automatic)
- 30 events, 30 double taps detected (2nd tap 100-400 ms after tap 1, fast-rise trigger 40 mV)  | discs used: ABC
- Pico processing lag (max per event) ms 11 (11-11)  [overrun above 51 ms]
- angle=0 dist=12 tool=knuckle side=10 chA=F1 chB=F2 chC=F3 load=frame500: double 5/5 | gap ms 204 (200-219) | ringing died after ms 128 (102-131) | tap1 first A5 B0 C0, lag A->B us 200 (200-224) | tap2 first A5 B0 C0, lag A->B us 188 (158-212)
- angle=60 dist=12 tool=knuckle side=10 chA=F1 chB=F2 chC=F3 load=frame500: double 5/5 | gap ms 209 (188-233) | ringing died after ms 118 (112-118) | tap1 first A1 B4 C0, lag A->B us -58 (-304-26) | tap2 first A0 B5 C0, lag A->B us -52 (-280--10)
- angle=120 dist=12 tool=knuckle side=10 chA=F1 chB=F2 chC=F3 load=frame500: double 5/5 | gap ms 204 (198-209) | ringing died after ms 133 (124-166) | tap1 first A0 B5 C0, lag A->B us -610 (-670--466) | tap2 first A0 B5 C0, lag A->B us -658 (-790--502)
- angle=180 dist=12 tool=knuckle side=10 chA=F1 chB=F2 chC=F3 load=frame500: double 5/5 | gap ms 217 (199-231) | ringing died after ms 144 (95-146) | tap1 first A0 B4 C1, lag A->B us -634 (-862--490) | tap2 first A0 B5 C0, lag A->B us -682 (-802--526)
- angle=240 dist=12 tool=knuckle side=10 chA=F1 chB=F2 chC=F3 load=frame500: double 5/5 | gap ms 228 (201-240) | ringing died after ms 143 (131-158) | tap1 first A0 B0 C5, lag A->B us -340 (-964--298) | tap2 first A0 B2 C3, lag A->B us -1036 (-1090--172)
- angle=300 dist=12 tool=knuckle side=10 chA=F1 chB=F2 chC=F3 load=frame500: double 5/5 | gap ms 222 (103-244) | ringing died after ms 150 (131-174) | tap1 first A0 B0 C5, lag A->B us -58 (-70-32) | tap2 first A0 B0 C4, lag A->B us 38 (-46-164)
