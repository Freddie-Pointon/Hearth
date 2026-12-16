# T060 tri_finger30

- date: 2026-12-06 17:00
- setup: C11
- command: `py tap.py tri_finger30 --double --sweep 30 --taps 3 --dist 12 --tool finger --tags side=10 chA=P2b chB=P4 chC=P3 paper=holes --thr 30 --config C11`
- mode: double tap (one ARMED = one double tap); discs used: ABC
- blocks: angle=0 dist=12 tool=finger side=10 chA=P2b chB=P4 chC=P3 paper=holes x3; angle=30 dist=12 tool=finger side=10 chA=P2b chB=P4 chC=P3 paper=holes x3; angle=60 dist=12 tool=finger side=10 chA=P2b chB=P4 chC=P3 paper=holes x3; angle=90 dist=12 tool=finger side=10 chA=P2b chB=P4 chC=P3 paper=holes x3; angle=120 dist=12 tool=finger side=10 chA=P2b chB=P4 chC=P3 paper=holes x3; angle=150 dist=12 tool=finger side=10 chA=P2b chB=P4 chC=P3 paper=holes x3; angle=180 dist=12 tool=finger side=10 chA=P2b chB=P4 chC=P3 paper=holes x3; angle=210 dist=12 tool=finger side=10 chA=P2b chB=P4 chC=P3 paper=holes x3; angle=240 dist=12 tool=finger side=10 chA=P2b chB=P4 chC=P3 paper=holes x3; angle=270 dist=12 tool=finger side=10 chA=P2b chB=P4 chC=P3 paper=holes x3; angle=300 dist=12 tool=finger side=10 chA=P2b chB=P4 chC=P3 paper=holes x3; angle=330 dist=12 tool=finger side=10 chA=P2b chB=P4 chC=P3 paper=holes x3
- capture: 166.7 kS/s per disc, snapshots pre 10 / post 15 ms around each tap; trigger on fast rises (sample minus the mean of the previous 2 ms) above 30 mV for 3 samples in a row
- double tap: 2nd tap 100-400 ms after tap 1; ringing 'died' once every disc < 50 % of the trigger for 5 ms (report only); envelope 450 ms
- code: files-f87f0fd98e | cap-1.4 fs=500000 ring=30000 | 3.4.0; MicroPython v1.29.0 on 2026-08-24 | Pico heap free 147 KB

## Summary (automatic)
- 36 events, 36 double taps detected (2nd tap 100-400 ms after tap 1, fast-rise trigger 30 mV)  | discs used: ABC
- Pico processing lag (max per event) ms 11 (11-11)  [overrun above 51 ms]
- angle=0 dist=12 tool=finger side=10 chA=P2b chB=P4 chC=P3 paper=holes: double 3/3 | gap ms 196 (178-199) | ringing died after ms - | tap1 first A0 B3 C0, lag A->B us -586 (-1012--472) | tap2 first A0 B3 C0, lag A->B us -856 (-976--454)
- angle=30 dist=12 tool=finger side=10 chA=P2b chB=P4 chC=P3 paper=holes: double 3/3 | gap ms 209 (100-233) | ringing died after ms 194 (187-200) | tap1 first A0 B1 C2, lag A->B us -226 (-3226--40) | tap2 first A0 B2 C0, lag A->B us -1276 (-1546--1006)
- angle=60 dist=12 tool=finger side=10 chA=P2b chB=P4 chC=P3 paper=holes: double 3/3 | gap ms 242 (228-253) | ringing died after ms 190 (188-191) | tap1 first A0 B3 C0, lag A->B us -2656 (-2680--1360) | tap2 first A0 B3 C0, lag A->B us -2866 (-3262--2758)
- angle=90 dist=12 tool=finger side=10 chA=P2b chB=P4 chC=P3 paper=holes: double 3/3 | gap ms 241 (224-250) | ringing died after ms 152 (151-209) | tap1 first A0 B3 C0, lag A->B us -2416 (-2482--2344) | tap2 first A0 B3 C0, lag A->B us -3304 (-4012--2998)
- angle=120 dist=12 tool=finger side=10 chA=P2b chB=P4 chC=P3 paper=holes: double 3/3 | gap ms 239 (219-245) | ringing died after ms 370 (218-386) | tap1 first A0 B3 C0, lag A->B us -2722 (-2992--2560) | tap2 first A0 B3 C0, lag A->B us -4120 (-4534--3988)
- angle=150 dist=12 tool=finger side=10 chA=P2b chB=P4 chC=P3 paper=holes: double 3/3 | gap ms 227 (223-232) | ringing died after ms 228 (183-416) | tap1 first A0 B3 C0, lag A->B us -3004 (-3454--2734) | tap2 first A0 B3 C0, lag A->B us -4204 (-5038--4144)
- angle=180 dist=12 tool=finger side=10 chA=P2b chB=P4 chC=P3 paper=holes: double 3/3 | gap ms 102 (102-241) | ringing died after ms 242 (238-246) | tap1 first A0 B3 C0, lag A->B us -2668 (-2698--2614) | tap2 first A0 B1 C0, lag A->B us -2752
- angle=210 dist=12 tool=finger side=10 chA=P2b chB=P4 chC=P3 paper=holes: double 3/3 | gap ms 220 (102-250) | ringing died after ms 190 (189-190) | tap1 first A0 B0 C3, lag A->B us -1774 (-1816--1702) | tap2 first A0 B2 C0, lag A->B us -1867 (-1870--1864)
- angle=240 dist=12 tool=finger side=10 chA=P2b chB=P4 chC=P3 paper=holes: double 3/3 | gap ms 252 (221-270) | ringing died after ms 435 | tap1 first A0 B0 C3, lag A->B us -1090 (-1102--1036) | tap2 first A0 B2 C1, lag A->B us -922 (-1024--772)
- angle=270 dist=12 tool=finger side=10 chA=P2b chB=P4 chC=P3 paper=holes: double 3/3 | gap ms 224 (118-233) | ringing died after ms 374 (334-414) | tap1 first A0 B1 C2, lag A->B us -76 (-118--34) | tap2 first A0 B0 C2, lag A->B us -31 (-64-2)
- angle=300 dist=12 tool=finger side=10 chA=P2b chB=P4 chC=P3 paper=holes: double 3/3 | gap ms 255 (253-255) | ringing died after ms 207 (149-414) | tap1 first A0 B0 C3, lag A->B us -70 (-136-284) | tap2 first A0 B0 C3, lag A->B us 158 (104-260)
- angle=330 dist=12 tool=finger side=10 chA=P2b chB=P4 chC=P3 paper=holes: double 3/3 | gap ms 251 (240-263) | ringing died after ms 210 (175-245) | tap1 first A0 B2 C1, lag A->B us -70 (-190--52) | tap2 first A0 B1 C2, lag A->B us 80 (-46-344)
