# T077 mass_base_knuckle

- date: 2026-12-07 15:54
- setup: C14
- command: `py tap.py mass_base_knuckle --double --sweep 30 --taps 3 --dist 12 --tool knuckle --tags side=10 chA=P2b chB=P4 chC=P3 paper=holes rot=90 load=legs --thr 40 --config C14`
- mode: double tap (one ARMED = one double tap); discs used: ABC
- blocks: angle=0 dist=12 tool=knuckle side=10 chA=P2b chB=P4 chC=P3 paper=holes rot=90 load=legs x3; angle=30 dist=12 tool=knuckle side=10 chA=P2b chB=P4 chC=P3 paper=holes rot=90 load=legs x3; angle=60 dist=12 tool=knuckle side=10 chA=P2b chB=P4 chC=P3 paper=holes rot=90 load=legs x3; angle=90 dist=12 tool=knuckle side=10 chA=P2b chB=P4 chC=P3 paper=holes rot=90 load=legs x3; angle=120 dist=12 tool=knuckle side=10 chA=P2b chB=P4 chC=P3 paper=holes rot=90 load=legs x3; angle=150 dist=12 tool=knuckle side=10 chA=P2b chB=P4 chC=P3 paper=holes rot=90 load=legs x3; angle=180 dist=12 tool=knuckle side=10 chA=P2b chB=P4 chC=P3 paper=holes rot=90 load=legs x3; angle=210 dist=12 tool=knuckle side=10 chA=P2b chB=P4 chC=P3 paper=holes rot=90 load=legs x3; angle=240 dist=12 tool=knuckle side=10 chA=P2b chB=P4 chC=P3 paper=holes rot=90 load=legs x3; angle=270 dist=12 tool=knuckle side=10 chA=P2b chB=P4 chC=P3 paper=holes rot=90 load=legs x3; angle=300 dist=12 tool=knuckle side=10 chA=P2b chB=P4 chC=P3 paper=holes rot=90 load=legs x3; angle=330 dist=12 tool=knuckle side=10 chA=P2b chB=P4 chC=P3 paper=holes rot=90 load=legs x3
- capture: 166.7 kS/s per disc, snapshots pre 10 / post 15 ms around each tap; trigger on fast rises (sample minus the mean of the previous 2 ms) above 40 mV for 3 samples in a row
- double tap: 2nd tap 100-400 ms after tap 1; ringing 'died' once every disc < 50 % of the trigger for 5 ms (report only); envelope 450 ms
- code: files-c90289df53 | cap-1.7a fs=500000 ring=30000 | 3.4.0; MicroPython v1.29.0 on 2026-08-24 | Pico heap free 73 KB

## Summary (automatic)
- 36 events, 27 double taps detected (2nd tap 100-400 ms after tap 1, fast-rise trigger 40 mV)  | discs used: ABC
- Pico processing lag (max per event) ms 11 (11-18)  [overrun above 51 ms]
- angle=0 dist=12 tool=knuckle side=10 chA=P2b chB=P4 chC=P3 paper=holes rot=90 load=legs: double 3/3 | gap ms 205 (100-210) | ringing died after ms - | tap1 first A0 B2 C0, lag A->B us -133 (-238--28) | tap2 first A1 B1 C0, lag A->B us -13 (-52-26)
- angle=30 dist=12 tool=knuckle side=10 chA=P2b chB=P4 chC=P3 paper=holes rot=90 load=legs: double 3/3 | gap ms 208 (101-217) | ringing died after ms - | tap1 first A0 B3 C0, lag A->B us -112 (-502--10) | tap2 first A0 B2 C0, lag A->B us -61 (-70--52)
- angle=60 dist=12 tool=knuckle side=10 chA=P2b chB=P4 chC=P3 paper=holes rot=90 load=legs: double 2/3 | gap ms 226 (225-227) | ringing died after ms - | tap1 first A0 B2 C0, lag A->B us -280 (-334--226) | tap2 first A0 B2 C0, lag A->B us -316 (-376--256)
- angle=90 dist=12 tool=knuckle side=10 chA=P2b chB=P4 chC=P3 paper=holes rot=90 load=legs: double 2/3 | gap ms 164 (102-226) | ringing died after ms 242 (165-319) | tap1 first A0 B3 C0, lag A->B us -508 (-550--460) | tap2 first A0 B1 C0, lag A->B us -496
- angle=120 dist=12 tool=knuckle side=10 chA=P2b chB=P4 chC=P3 paper=holes rot=90 load=legs: double 3/3 | gap ms 242 (241-245) | ringing died after ms 211 (196-222) | tap1 first A0 B3 C0, lag A->B us -682 (-730--652) | tap2 first A0 B3 C0, lag A->B us -640 (-874--628)
- angle=150 dist=12 tool=knuckle side=10 chA=P2b chB=P4 chC=P3 paper=holes rot=90 load=legs: double 3/3 | gap ms 223 (174-248) | ringing died after ms 206 | tap1 first A0 B2 C0, lag A->B us -1180 (-1198--1162) | tap2 first A0 B3 C0, lag A->B us -1324 (-1372--1234)
- angle=180 dist=12 tool=knuckle side=10 chA=P2b chB=P4 chC=P3 paper=holes rot=90 load=legs: double 2/3 | gap ms 211 (192-231) | ringing died after ms - | tap1 first A0 B2 C0, lag A->B us -1003 (-1024--982) | tap2 first A0 B2 C0, lag A->B us -994 (-1006--982)
- angle=210 dist=12 tool=knuckle side=10 chA=P2b chB=P4 chC=P3 paper=holes rot=90 load=legs: double 3/3 | gap ms 104 (104-236) | ringing died after ms 342 | tap1 first A0 B3 C0, lag A->B us -298 (-346--286) | tap2 first A0 B1 C0, lag A->B us -886
- angle=240 dist=12 tool=knuckle side=10 chA=P2b chB=P4 chC=P3 paper=holes rot=90 load=legs: double 1/3 | gap ms 217 | ringing died after ms - | tap1 first A0 B3 C0, lag A->B us -760 (-916--706) | tap2 first A0 B1 C0, lag A->B us -844
- angle=270 dist=12 tool=knuckle side=10 chA=P2b chB=P4 chC=P3 paper=holes rot=90 load=legs: double 2/3 | gap ms 228 (223-234) | ringing died after ms - | tap1 first A0 B2 C1, lag A->B us -472 (-490--430) | tap2 first A0 B2 C0, lag A->B us -553 (-556--550)
- angle=300 dist=12 tool=knuckle side=10 chA=P2b chB=P4 chC=P3 paper=holes rot=90 load=legs: double 1/3 | gap ms 242 | ringing died after ms - | tap1 first A2 B1 C0, lag A->B us 38 (-76-98) | tap2 first A0 B1 C0, lag A->B us -130
- angle=330 dist=12 tool=knuckle side=10 chA=P2b chB=P4 chC=P3 paper=holes rot=90 load=legs: double 2/3 | gap ms 228 (226-230) | ringing died after ms - | tap1 first A3 B0 C0, lag A->B us 746 (566-782) | tap2 first A2 B0 C0, lag A->B us 836 (818-854)
