# T086 balance_c18

- date: 2026-12-10 15:33
- setup: C18
- command: `py tap.py balance_c18 angle=0 dist=12 tool=knuckle side=10 chA=F1 chB=F3 chC=F2 load=frame500:5 angle=60 dist=12 tool=knuckle side=10 chA=F1 chB=F3 chC=F2 load=frame500:5 angle=120 dist=12 tool=knuckle side=10 chA=F1 chB=F3 chC=F2 load=frame500:5 angle=180 dist=12 tool=knuckle side=10 chA=F1 chB=F3 chC=F2 load=frame500:5 angle=240 dist=12 tool=knuckle side=10 chA=F1 chB=F3 chC=F2 load=frame500:5 angle=300 dist=12 tool=knuckle side=10 chA=F1 chB=F3 chC=F2 load=frame500:5 --double --thr 40 --config C18`
- mode: double tap (one ARMED = one double tap); discs used: ABC
- blocks: angle=0 dist=12 tool=knuckle side=10 chA=F1 chB=F3 chC=F2 load=frame500 x5; angle=60 dist=12 tool=knuckle side=10 chA=F1 chB=F3 chC=F2 load=frame500 x5; angle=120 dist=12 tool=knuckle side=10 chA=F1 chB=F3 chC=F2 load=frame500 x5; angle=180 dist=12 tool=knuckle side=10 chA=F1 chB=F3 chC=F2 load=frame500 x5; angle=240 dist=12 tool=knuckle side=10 chA=F1 chB=F3 chC=F2 load=frame500 x5; angle=300 dist=12 tool=knuckle side=10 chA=F1 chB=F3 chC=F2 load=frame500 x5
- capture: 166.7 kS/s per disc, snapshots pre 10 / post 15 ms around each tap; trigger on fast rises (sample minus the mean of the previous 2 ms) above 40 mV for 3 samples in a row
- double tap: 2nd tap 100-400 ms after tap 1; ringing 'died' once every disc < 50 % of the trigger for 5 ms (report only); envelope 450 ms
- code: files-770b5971f0 | cap-1.7a fs=500000 ring=30000 | 3.4.0; MicroPython v1.29.0 on 2026-08-24 | Pico heap free 73 KB
