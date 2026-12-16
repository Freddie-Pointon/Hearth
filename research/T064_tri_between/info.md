# T064 tri_between

- date: 2026-12-06 17:26
- setup: C11
- command: `py tap.py tri_between --double angle=15 dist=12 tool=knuckle side=10 chA=P2b chB=P4 chC=P3 paper=holes:3 angle=75 dist=12 tool=knuckle side=10 chA=P2b chB=P4 chC=P3 paper=holes:3 angle=135 dist=12 tool=knuckle side=10 chA=P2b chB=P4 chC=P3 paper=holes:3 angle=195 dist=12 tool=knuckle side=10 chA=P2b chB=P4 chC=P3 paper=holes:3 angle=255 dist=12 tool=knuckle side=10 chA=P2b chB=P4 chC=P3 paper=holes:3 angle=315 dist=12 tool=knuckle side=10 chA=P2b chB=P4 chC=P3 paper=holes:3 --thr 40 --config C11`
- mode: double tap (one ARMED = one double tap); discs used: ABC
- blocks: angle=15 dist=12 tool=knuckle side=10 chA=P2b chB=P4 chC=P3 paper=holes x3; angle=75 dist=12 tool=knuckle side=10 chA=P2b chB=P4 chC=P3 paper=holes x3; angle=135 dist=12 tool=knuckle side=10 chA=P2b chB=P4 chC=P3 paper=holes x3; angle=195 dist=12 tool=knuckle side=10 chA=P2b chB=P4 chC=P3 paper=holes x3; angle=255 dist=12 tool=knuckle side=10 chA=P2b chB=P4 chC=P3 paper=holes x3; angle=315 dist=12 tool=knuckle side=10 chA=P2b chB=P4 chC=P3 paper=holes x3
- capture: 166.7 kS/s per disc, snapshots pre 10 / post 15 ms around each tap; trigger on fast rises (sample minus the mean of the previous 2 ms) above 40 mV for 3 samples in a row
- double tap: 2nd tap 100-400 ms after tap 1; ringing 'died' once every disc < 50 % of the trigger for 5 ms (report only); envelope 450 ms
- code: files-f87f0fd98e | cap-1.4 fs=500000 ring=30000 | 3.4.0; MicroPython v1.29.0 on 2026-08-24 | Pico heap free 147 KB

## Summary (automatic)
- 18 events, 18 double taps detected (2nd tap 100-400 ms after tap 1, fast-rise trigger 40 mV)  | discs used: ABC
- Pico processing lag (max per event) ms 11 (11-11)  [overrun above 51 ms]
- angle=15 dist=12 tool=knuckle side=10 chA=P2b chB=P4 chC=P3 paper=holes: double 3/3 | gap ms 214 (198-215) | ringing died after ms 168 (130-182) | tap1 first A1 B0 C2, lag A->B us 188 (74-638) | tap2 first A0 B0 C3, lag A->B us 164 (92-218)
- angle=75 dist=12 tool=knuckle side=10 chA=P2b chB=P4 chC=P3 paper=holes: double 3/3 | gap ms 197 (196-206) | ringing died after ms 169 (130-170) | tap1 first A0 B3 C0, lag A->B us -490 (-682--460) | tap2 first A0 B3 C0, lag A->B us -388 (-454--352)
- angle=135 dist=12 tool=knuckle side=10 chA=P2b chB=P4 chC=P3 paper=holes: double 3/3 | gap ms 197 (191-212) | ringing died after ms 132 (125-133) | tap1 first A0 B3 C0, lag A->B us -370 (-400--364) | tap2 first A0 B3 C0, lag A->B us -1102 (-1120--1024)
- angle=195 dist=12 tool=knuckle side=10 chA=P2b chB=P4 chC=P3 paper=holes: double 3/3 | gap ms 212 (194-219) | ringing died after ms 129 (126-133) | tap1 first A0 B3 C0, lag A->B us -586 (-598--514) | tap2 first A0 B3 C0, lag A->B us -826 (-1312--646)
- angle=255 dist=12 tool=knuckle side=10 chA=P2b chB=P4 chC=P3 paper=holes: double 3/3 | gap ms 204 (203-206) | ringing died after ms 179 (178-181) | tap1 first A0 B3 C0, lag A->B us -598 (-688--586) | tap2 first A0 B3 C0, lag A->B us -730 (-1480--616)
- angle=315 dist=12 tool=knuckle side=10 chA=P2b chB=P4 chC=P3 paper=holes: double 3/3 | gap ms 101 (101-101) | ringing died after ms 194 (191-200) | tap1 first A0 B3 C0, lag A->B us -586 (-736--550)

## Label correction (6 Dec 2026, 17:50)
The blocks were tagged angle=15/75/135/195/255/315, but the taps were actually made at 15/45/75/105/135/165 deg (the user ran the first half of a 30-deg in-between sweep; 6 blocks x 3 double taps). The tags column of events.csv was corrected to the angles actually tapped (15->15, 75->45, 135->75, 195->105, 255->135, 315->165). Raw data/*.npz untouched. The summary above (angle errors) was computed with the wrong tags and is not valid; re-score with `py tap.py --replot T064` or `py -m analysis.tap_model`. T065 repeats these spots plus 195-345 deg.
