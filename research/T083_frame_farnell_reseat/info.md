# T083 frame_farnell_reseat

- date: 2026-12-10 13:00
- setup: C16
- command: `py tap.py frame_farnell_reseat angle=0 dist=12 tool=knuckle side=10 chA=F1 chB=F3 chC=F2 load=frame500 reseat=1:5 angle=60 dist=12 tool=knuckle side=10 chA=F1 chB=F3 chC=F2 load=frame500 reseat=1:5 angle=120 dist=12 tool=knuckle side=10 chA=F1 chB=F3 chC=F2 load=frame500 reseat=1:5 angle=180 dist=12 tool=knuckle side=10 chA=F1 chB=F3 chC=F2 load=frame500 reseat=1:5 angle=240 dist=12 tool=knuckle side=10 chA=F1 chB=F3 chC=F2 load=frame500 reseat=1:5 angle=300 dist=12 tool=knuckle side=10 chA=F1 chB=F3 chC=F2 load=frame500 reseat=1:5 --double --thr 40 --config C16`
- mode: double tap (one ARMED = one double tap); discs used: ABC
- blocks: angle=0 dist=12 tool=knuckle side=10 chA=F1 chB=F3 chC=F2 load=frame500 reseat=1 x5; angle=60 dist=12 tool=knuckle side=10 chA=F1 chB=F3 chC=F2 load=frame500 reseat=1 x5; angle=120 dist=12 tool=knuckle side=10 chA=F1 chB=F3 chC=F2 load=frame500 reseat=1 x5; angle=180 dist=12 tool=knuckle side=10 chA=F1 chB=F3 chC=F2 load=frame500 reseat=1 x5; angle=240 dist=12 tool=knuckle side=10 chA=F1 chB=F3 chC=F2 load=frame500 reseat=1 x5; angle=300 dist=12 tool=knuckle side=10 chA=F1 chB=F3 chC=F2 load=frame500 reseat=1 x5
- capture: 166.7 kS/s per disc, snapshots pre 10 / post 15 ms around each tap; trigger on fast rises (sample minus the mean of the previous 2 ms) above 40 mV for 3 samples in a row
- double tap: 2nd tap 100-400 ms after tap 1; ringing 'died' once every disc < 50 % of the trigger for 5 ms (report only); envelope 450 ms
- code: files-2007aa8a93 | cap-1.7a fs=500000 ring=30000 | 3.4.0; MicroPython v1.29.0 on 2026-08-24 | Pico heap free 73 KB

## Summary (automatic)
- 30 events, 30 double taps detected (2nd tap 100-400 ms after tap 1, fast-rise trigger 40 mV)  | discs used: ABC
- Pico processing lag (max per event) ms 11 (11-11)  [overrun above 51 ms]
- angle=0 dist=12 tool=knuckle side=10 chA=F1 chB=F3 chC=F2 load=frame500 reseat=1: double 5/5 | gap ms 241 (216-255) | ringing died after ms 182 (175-417) | tap1 first A5 B0 C0, lag A->B us 380 (350-446) | tap2 first A5 B0 C0, lag A->B us 392 (374-416)
- angle=60 dist=12 tool=knuckle side=10 chA=F1 chB=F3 chC=F2 load=frame500 reseat=1: double 5/5 | gap ms 265 (240-285) | ringing died after ms 201 (151-235) | tap1 first A0 B5 C0, lag A->B us -310 (-352--244) | tap2 first A0 B5 C0, lag A->B us -274 (-358--232)
- angle=120 dist=12 tool=knuckle side=10 chA=F1 chB=F3 chC=F2 load=frame500 reseat=1: double 5/5 | gap ms 239 (232-250) | ringing died after ms 157 (143-371) | tap1 first A0 B5 C0, lag A->B us -484 (-514--466) | tap2 first A0 B5 C0, lag A->B us -502 (-538--460)
- angle=180 dist=12 tool=knuckle side=10 chA=F1 chB=F3 chC=F2 load=frame500 reseat=1: double 5/5 | gap ms 240 (221-248) | ringing died after ms 146 (137-225) | tap1 first A0 B1 C4, lag A->B us -184 (-202--148) | tap2 first A0 B4 C1, lag A->B us -172 (-232--118)
- angle=240 dist=12 tool=knuckle side=10 chA=F1 chB=F3 chC=F2 load=frame500 reseat=1: double 5/5 | gap ms 250 (234-262) | ringing died after ms 173 (138-187) | tap1 first A1 B3 C1, lag A->B us -4 (-232-380) | tap2 first A0 B3 C2, lag A->B us -148 (-298--64)
- angle=300 dist=12 tool=knuckle side=10 chA=F1 chB=F3 chC=F2 load=frame500 reseat=1: double 5/5 | gap ms 256 (243-262) | ringing died after ms 169 (141-234) | tap1 first A0 B0 C5, lag A->B us -28 (-94-482) | tap2 first A0 B0 C5, lag A->B us 512 (494-536)
