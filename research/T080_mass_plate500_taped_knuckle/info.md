# T080 mass_plate500_taped_knuckle

- date: 2026-12-07 16:12
- setup: C15
- command: `py tap.py mass_plate500_taped_knuckle angle=90 dist=12 tool=knuckle side=10 chA=P2b chB=P4 chC=P3 paper=holes rot=90 load=board500 fixed=mass:5 angle=120 dist=12 tool=knuckle side=10 chA=P2b chB=P4 chC=P3 paper=holes rot=90 load=board500 fixed=mass:5 angle=150 dist=12 tool=knuckle side=10 chA=P2b chB=P4 chC=P3 paper=holes rot=90 load=board500 fixed=mass:5 angle=240 dist=12 tool=knuckle side=10 chA=P2b chB=P4 chC=P3 paper=holes rot=90 load=board500 fixed=mass:5 angle=270 dist=12 tool=knuckle side=10 chA=P2b chB=P4 chC=P3 paper=holes rot=90 load=board500 fixed=mass:5 angle=300 dist=12 tool=knuckle side=10 chA=P2b chB=P4 chC=P3 paper=holes rot=90 load=board500 fixed=mass:5 --double --thr 40 --config C15`
- mode: double tap (one ARMED = one double tap); discs used: ABC
- blocks: angle=90 dist=12 tool=knuckle side=10 chA=P2b chB=P4 chC=P3 paper=holes rot=90 load=board500 fixed=mass x5; angle=120 dist=12 tool=knuckle side=10 chA=P2b chB=P4 chC=P3 paper=holes rot=90 load=board500 fixed=mass x5; angle=150 dist=12 tool=knuckle side=10 chA=P2b chB=P4 chC=P3 paper=holes rot=90 load=board500 fixed=mass x5; angle=240 dist=12 tool=knuckle side=10 chA=P2b chB=P4 chC=P3 paper=holes rot=90 load=board500 fixed=mass x5; angle=270 dist=12 tool=knuckle side=10 chA=P2b chB=P4 chC=P3 paper=holes rot=90 load=board500 fixed=mass x5; angle=300 dist=12 tool=knuckle side=10 chA=P2b chB=P4 chC=P3 paper=holes rot=90 load=board500 fixed=mass x5
- capture: 166.7 kS/s per disc, snapshots pre 10 / post 15 ms around each tap; trigger on fast rises (sample minus the mean of the previous 2 ms) above 40 mV for 3 samples in a row
- double tap: 2nd tap 100-400 ms after tap 1; ringing 'died' once every disc < 50 % of the trigger for 5 ms (report only); envelope 450 ms
- code: files-c90289df53 | cap-1.7a fs=500000 ring=30000 | 3.4.0; MicroPython v1.29.0 on 2026-08-24 | Pico heap free 73 KB

## Summary (automatic)
- 30 events, 29 double taps detected (2nd tap 100-400 ms after tap 1, fast-rise trigger 40 mV)  | discs used: ABC
- Pico processing lag (max per event) ms 11 (11-11)  [overrun above 51 ms]
- angle=90 dist=12 tool=knuckle side=10 chA=P2b chB=P4 chC=P3 paper=holes rot=90 load=board500 fixed=mass: double 5/5 | gap ms 202 (187-210) | ringing died after ms 151 (136-417) | tap1 first A0 B5 C0, lag A->B us -1072 (-2044--412) | tap2 first A0 B5 C0, lag A->B us -1576 (-2518--1384)
- angle=120 dist=12 tool=knuckle side=10 chA=P2b chB=P4 chC=P3 paper=holes rot=90 load=board500 fixed=mass: double 5/5 | gap ms 197 (185-225) | ringing died after ms 146 (140-149) | tap1 first A0 B5 C0, lag A->B us -1702 (-3616--784) | tap2 first A0 B5 C0, lag A->B us -598 (-694--568)
- angle=150 dist=12 tool=knuckle side=10 chA=P2b chB=P4 chC=P3 paper=holes rot=90 load=board500 fixed=mass: double 5/5 | gap ms 230 (216-242) | ringing died after ms 162 (159-400) | tap1 first A0 B5 C0, lag A->B us -448 (-514--400) | tap2 first A0 B5 C0, lag A->B us -610 (-1864--502)
- angle=240 dist=12 tool=knuckle side=10 chA=P2b chB=P4 chC=P3 paper=holes rot=90 load=board500 fixed=mass: double 4/5 | gap ms 208 (198-214) | ringing died after ms 154 (150-190) | tap1 first A1 B1 C2, lag A->B us -46 (-166-8) | tap2 first A0 B3 C1, lag A->B us -121 (-220--40)
- angle=270 dist=12 tool=knuckle side=10 chA=P2b chB=P4 chC=P3 paper=holes rot=90 load=board500 fixed=mass: double 5/5 | gap ms 224 (215-247) | ringing died after ms 188 (144-232) | tap1 first A3 B0 C2, lag A->B us 182 (-334-422) | tap2 first A1 B0 C4, lag A->B us -196 (-1342-260)
- angle=300 dist=12 tool=knuckle side=10 chA=P2b chB=P4 chC=P3 paper=holes rot=90 load=board500 fixed=mass: double 5/5 | gap ms 230 (100-242) | ringing died after ms 243 | tap1 first A5 B0 C0, lag A->B us 242 (230-290) | tap2 first A3 B2 C0, lag A->B us 194 (188-218)
