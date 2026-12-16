# T101 foot_vs_table

- date: 2026-12-13 15:15
- setup: C20
- command: `py tap.py foot_vs_table on=foot foot=A tool=pen surface=mdf led=fitted:8 on=foot foot=B tool=pen surface=mdf led=fitted:8 on=foot foot=C tool=pen surface=mdf led=fitted:8 on=table dist=3-5cm_from_foot near=ABC tool=pen surface=mdf led=fitted:12 on=table dist=far angle=mixed tool=pen surface=mdf led=fitted:10 --double --thr 30 --min-gap 180 --config C20`
- mode: double tap (one ARMED = one double tap); discs used: ABC
- blocks: on=foot foot=A tool=pen surface=mdf led=fitted x8; on=foot foot=B tool=pen surface=mdf led=fitted x8; on=foot foot=C tool=pen surface=mdf led=fitted x8; on=table dist=3-5cm_from_foot near=ABC tool=pen surface=mdf led=fitted x12; on=table dist=far angle=mixed tool=pen surface=mdf led=fitted x10
- capture: 166.7 kS/s per disc, snapshots pre 10 / post 15 ms around each tap; trigger on fast rises (sample minus the mean of the previous 2 ms) above 30 mV for 3 samples in a row
- double tap: 2nd tap 180-400 ms after tap 1; ringing 'died' once every disc < 50 % of the trigger for 5 ms (report only); envelope 450 ms
- sharpness gate: off
- code: files-d83d901143 | cap-1.7a fs=500000 ring=30000 | 3.4.0; MicroPython v1.29.0 on 2026-08-24 | Pico heap free 73 KB

## Summary (automatic)
- 46 events, 36 double taps detected (2nd tap 180-400 ms after tap 1, fast-rise trigger 30 mV)  | discs used: ABC
- Pico processing lag (max per event) ms 11 (11-18)  [overrun above 51 ms]
- on=foot foot=A tool=pen surface=mdf led=fitted: double 8/8 | gap ms 195 (180-200) | ringing died after ms 153 (131-165) | tap1 first A8 B0 C0, lag A->B us 4532 (4322-4952) | tap2 first A7 B0 C0, lag A->B us 4370 (1442-4610)
- on=foot foot=B tool=pen surface=mdf led=fitted: double 6/8 | gap ms 206 (180-399) | ringing died after ms 150 (43-180) | tap1 first A0 B7 C0, lag A->B us -412 (-742--400) | tap2 first A0 B6 C0, lag A->B us -748 (-1492--376)
- on=foot foot=C tool=pen surface=mdf led=fitted: double 7/8 | gap ms 210 (190-214) | ringing died after ms 143 (24-176) | tap1 first A0 B2 C6, lag A->B us 2111 (-1330-7052) | tap2 first A0 B1 C6, lag A->B us 2270 (-1414-3698)
- on=table dist=3-5cm_from_foot near=ABC tool=pen surface=mdf led=fitted: double 7/12 | gap ms 192 (180-221) | ringing died after ms 65 (48-104) | tap1 first A4 B3 C5, lag A->B us 41 (-190-3686) | tap2 first A3 B3 C0, lag A->B us -25 (-184-278)
- on=table dist=far angle=mixed tool=pen surface=mdf led=fitted: double 8/10 | gap ms 217 (201-251) | ringing died after ms 54 (35-73) | tap1 first A5 B2 C3, lag A->B us 68 (-136-164) | tap2 first A4 B2 C2, lag A->B us 53 (-58-320)
