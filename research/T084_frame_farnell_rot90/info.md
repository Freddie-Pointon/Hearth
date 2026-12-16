# T084 frame_farnell_rot90

- date: 2026-12-10 13:05
- setup: C16
- command: `py tap.py frame_farnell_rot90 angle=0 dist=12 tool=knuckle side=10 chA=F1 chB=F3 chC=F2 load=frame500 rot=90:5 angle=60 dist=12 tool=knuckle side=10 chA=F1 chB=F3 chC=F2 load=frame500 rot=90:5 angle=120 dist=12 tool=knuckle side=10 chA=F1 chB=F3 chC=F2 load=frame500 rot=90:5 angle=180 dist=12 tool=knuckle side=10 chA=F1 chB=F3 chC=F2 load=frame500 rot=90:5 angle=240 dist=12 tool=knuckle side=10 chA=F1 chB=F3 chC=F2 load=frame500 rot=90:5 angle=300 dist=12 tool=knuckle side=10 chA=F1 chB=F3 chC=F2 load=frame500 rot=90:5 --double --thr 40 --config C16`
- mode: double tap (one ARMED = one double tap); discs used: ABC
- blocks: angle=0 dist=12 tool=knuckle side=10 chA=F1 chB=F3 chC=F2 load=frame500 rot=90 x5; angle=60 dist=12 tool=knuckle side=10 chA=F1 chB=F3 chC=F2 load=frame500 rot=90 x5; angle=120 dist=12 tool=knuckle side=10 chA=F1 chB=F3 chC=F2 load=frame500 rot=90 x5; angle=180 dist=12 tool=knuckle side=10 chA=F1 chB=F3 chC=F2 load=frame500 rot=90 x5; angle=240 dist=12 tool=knuckle side=10 chA=F1 chB=F3 chC=F2 load=frame500 rot=90 x5; angle=300 dist=12 tool=knuckle side=10 chA=F1 chB=F3 chC=F2 load=frame500 rot=90 x5
- capture: 166.7 kS/s per disc, snapshots pre 10 / post 15 ms around each tap; trigger on fast rises (sample minus the mean of the previous 2 ms) above 40 mV for 3 samples in a row
- double tap: 2nd tap 100-400 ms after tap 1; ringing 'died' once every disc < 50 % of the trigger for 5 ms (report only); envelope 450 ms
- code: files-2007aa8a93 | cap-1.7a fs=500000 ring=30000 | 3.4.0; MicroPython v1.29.0 on 2026-08-24 | Pico heap free 73 KB

## Summary (automatic)
- 30 events, 30 double taps detected (2nd tap 100-400 ms after tap 1, fast-rise trigger 40 mV)  | discs used: ABC
- Pico processing lag (max per event) ms 11 (11-11)  [overrun above 51 ms]
- angle=0 dist=12 tool=knuckle side=10 chA=F1 chB=F3 chC=F2 load=frame500 rot=90: double 5/5 | gap ms 241 (227-245) | ringing died after ms 187 (143-211) | tap1 first A5 B0 C0, lag A->B us 620 (584-674) | tap2 first A5 B0 C0, lag A->B us 602 (548-692)
- angle=60 dist=12 tool=knuckle side=10 chA=F1 chB=F3 chC=F2 load=frame500 rot=90: double 5/5 | gap ms 225 (202-230) | ringing died after ms 143 (77-161) | tap1 first A4 B1 C0, lag A->B us 2 (-22-50) | tap2 first A1 B4 C0, lag A->B us -58 (-106-38)
- angle=120 dist=12 tool=knuckle side=10 chA=F1 chB=F3 chC=F2 load=frame500 rot=90: double 5/5 | gap ms 217 (202-222) | ringing died after ms 110 (90-141) | tap1 first A0 B5 C0, lag A->B us -790 (-820--244) | tap2 first A0 B5 C0, lag A->B us -814 (-850--238)
- angle=180 dist=12 tool=knuckle side=10 chA=F1 chB=F3 chC=F2 load=frame500 rot=90: double 5/5 | gap ms 208 (202-229) | ringing died after ms 113 (89-143) | tap1 first A0 B4 C1, lag A->B us -568 (-598--70) | tap2 first A0 B4 C1, lag A->B us -160 (-586--58)
- angle=240 dist=12 tool=knuckle side=10 chA=F1 chB=F3 chC=F2 load=frame500 rot=90: double 5/5 | gap ms 225 (215-229) | ringing died after ms 105 (103-150) | tap1 first A0 B0 C5, lag A->B us -82 (-94--40) | tap2 first A0 B0 C5, lag A->B us -82 (-100--64)
- angle=300 dist=12 tool=knuckle side=10 chA=F1 chB=F3 chC=F2 load=frame500 rot=90: double 5/5 | gap ms 231 (217-239) | ringing died after ms 146 (130-162) | tap1 first A5 B0 C0, lag A->B us 434 (62-2750) | tap2 first A5 B0 C0, lag A->B us 452 (434-482)
