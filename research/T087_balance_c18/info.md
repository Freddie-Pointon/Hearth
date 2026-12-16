# T087 balance_c18

- date: 2026-12-10 15:34
- setup: C18
- command: `py tap.py balance_c18 angle=0 dist=12 tool=knuckle side=10 chA=F1 chB=F3 chC=F2 load=frame500:5 angle=60 dist=12 tool=knuckle side=10 chA=F1 chB=F3 chC=F2 load=frame500:5 angle=120 dist=12 tool=knuckle side=10 chA=F1 chB=F3 chC=F2 load=frame500:5 angle=180 dist=12 tool=knuckle side=10 chA=F1 chB=F3 chC=F2 load=frame500:5 angle=240 dist=12 tool=knuckle side=10 chA=F1 chB=F3 chC=F2 load=frame500:5 angle=300 dist=12 tool=knuckle side=10 chA=F1 chB=F3 chC=F2 load=frame500:5 --double --thr 40 --config C18`
- mode: double tap (one ARMED = one double tap); discs used: ABC
- blocks: angle=0 dist=12 tool=knuckle side=10 chA=F1 chB=F3 chC=F2 load=frame500 x5; angle=60 dist=12 tool=knuckle side=10 chA=F1 chB=F3 chC=F2 load=frame500 x5; angle=120 dist=12 tool=knuckle side=10 chA=F1 chB=F3 chC=F2 load=frame500 x5; angle=180 dist=12 tool=knuckle side=10 chA=F1 chB=F3 chC=F2 load=frame500 x5; angle=240 dist=12 tool=knuckle side=10 chA=F1 chB=F3 chC=F2 load=frame500 x5; angle=300 dist=12 tool=knuckle side=10 chA=F1 chB=F3 chC=F2 load=frame500 x5
- capture: 166.7 kS/s per disc, snapshots pre 10 / post 15 ms around each tap; trigger on fast rises (sample minus the mean of the previous 2 ms) above 40 mV for 3 samples in a row
- double tap: 2nd tap 100-400 ms after tap 1; ringing 'died' once every disc < 50 % of the trigger for 5 ms (report only); envelope 450 ms
- code: files-770b5971f0 | cap-1.7a fs=500000 ring=30000 | 3.4.0; MicroPython v1.29.0 on 2026-08-24 | Pico heap free 73 KB

## Summary (automatic)
- 30 events, 25 double taps detected (2nd tap 100-400 ms after tap 1, fast-rise trigger 40 mV)  | discs used: ABC
- Pico processing lag (max per event) ms 11 (11-18)  [overrun above 51 ms]
- angle=0 dist=12 tool=knuckle side=10 chA=F1 chB=F3 chC=F2 load=frame500: double 3/5 | gap ms 201 (200-219) | ringing died after ms 119 (109-135) | tap1 first A5 B0 C0, lag A->B us 386 (368-440) | tap2 first A3 B0 C0, lag A->B us 404 (386-410)
- angle=60 dist=12 tool=knuckle side=10 chA=F1 chB=F3 chC=F2 load=frame500: double 5/5 | gap ms 217 (186-233) | ringing died after ms 122 (83-187) | tap1 first A0 B5 C0, lag A->B us -250 (-898--196) | tap2 first A0 B5 C0, lag A->B us -304 (-802--202)
- angle=120 dist=12 tool=knuckle side=10 chA=F1 chB=F3 chC=F2 load=frame500: double 3/5 | gap ms 194 (185-200) | ringing died after ms 112 (70-132) | tap1 first A0 B3 C0, lag A->B us -232 (-274--232) | tap2 first A0 B3 C0, lag A->B us -250 (-304--214)
- angle=180 dist=12 tool=knuckle side=10 chA=F1 chB=F3 chC=F2 load=frame500: double 5/5 | gap ms 227 (200-235) | ringing died after ms 104 (64-105) | tap1 first A0 B4 C0, lag A->B us -556 (-580--370) | tap2 first A0 B5 C0, lag A->B us -580 (-622--562)
- angle=240 dist=12 tool=knuckle side=10 chA=F1 chB=F3 chC=F2 load=frame500: double 4/5 | gap ms 206 (140-249) | ringing died after ms 78 (47-117) | tap1 first A0 B0 C3, lag A->B us -40 (-70-296) | tap2 first A0 B0 C4, lag A->B us 281 (-16-362)
- angle=300 dist=12 tool=knuckle side=10 chA=F1 chB=F3 chC=F2 load=frame500: double 5/5 | gap ms 246 (234-258) | ringing died after ms 84 (74-107) | tap1 first A0 B0 C5, lag A->B us 50 (14-602) | tap2 first A0 B0 C5, lag A->B us 44 (26-86)
