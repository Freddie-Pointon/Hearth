# T058 tri_sweep30

- date: 2026-12-06 15:02
- setup: C11
- command: `py tap.py tri_sweep30 --sweep 30 --taps 5 --dist 12 --tool pen --tags drop=2cm side=10 chA=P2b chB=P4 chC=P3 paper=holes --thr 60 --enter --config C11`
- blocks: angle=0 dist=12 tool=pen drop=2cm side=10 chA=P2b chB=P4 chC=P3 paper=holes x5; angle=30 dist=12 tool=pen drop=2cm side=10 chA=P2b chB=P4 chC=P3 paper=holes x5; angle=60 dist=12 tool=pen drop=2cm side=10 chA=P2b chB=P4 chC=P3 paper=holes x5; angle=90 dist=12 tool=pen drop=2cm side=10 chA=P2b chB=P4 chC=P3 paper=holes x5; angle=120 dist=12 tool=pen drop=2cm side=10 chA=P2b chB=P4 chC=P3 paper=holes x5; angle=150 dist=12 tool=pen drop=2cm side=10 chA=P2b chB=P4 chC=P3 paper=holes x5; angle=180 dist=12 tool=pen drop=2cm side=10 chA=P2b chB=P4 chC=P3 paper=holes x5; angle=210 dist=12 tool=pen drop=2cm side=10 chA=P2b chB=P4 chC=P3 paper=holes x5; angle=240 dist=12 tool=pen drop=2cm side=10 chA=P2b chB=P4 chC=P3 paper=holes x5; angle=270 dist=12 tool=pen drop=2cm side=10 chA=P2b chB=P4 chC=P3 paper=holes x5; angle=300 dist=12 tool=pen drop=2cm side=10 chA=P2b chB=P4 chC=P3 paper=holes x5; angle=330 dist=12 tool=pen drop=2cm side=10 chA=P2b chB=P4 chC=P3 paper=holes x5
- discs: ABC
- capture: 166.7 kS/s per disc, pre 20 ms, post 30 ms, trigger 60 mV, armed by Enter before every tap
- code: files-0ba7248f17 | cap-1.4 fs=500000 ring=30000 | 3.4.0; MicroPython v1.29.0 on 2026-08-24 | metrics v2

## Summary (automatic)
- 61 taps, 60 good (metrics v2: <15 kHz, shared onset threshold, discs ABC) | excluded: 1 not quiet at the start, 0 no onset, 0 flagged bad
- angle=0 dist=12 tool=pen drop=2cm side=10 chA=P2b chB=P4 chC=P3 paper=holes: n=5 | first A5 B0 C0 | peak mV 1722/933/1702 | early mV 1722/705/1702
- angle=30 dist=12 tool=pen drop=2cm side=10 chA=P2b chB=P4 chC=P3 paper=holes: n=5 | first A5 B0 C0 | peak mV 1741/1345/1699 | early mV 1741/1345/1699
- angle=60 dist=12 tool=pen drop=2cm side=10 chA=P2b chB=P4 chC=P3 paper=holes: n=5 | first A0 B5 C0 | peak mV 1710/1746/1684 | early mV 1710/1746/1684
- angle=90 dist=12 tool=pen drop=2cm side=10 chA=P2b chB=P4 chC=P3 paper=holes: n=5 | first A0 B5 C0 | peak mV 1689/1748/1694 | early mV 1689/1748/1694
- angle=120 dist=12 tool=pen drop=2cm side=10 chA=P2b chB=P4 chC=P3 paper=holes: n=5 | first A0 B5 C0 | peak mV 1428/1755/1699 | early mV 1428/1755/1699
- angle=150 dist=12 tool=pen drop=2cm side=10 chA=P2b chB=P4 chC=P3 paper=holes: n=5 | first A0 B5 C0 | peak mV 1393/1749/1700 | early mV 1393/1749/1700
- angle=180 dist=12 tool=pen drop=2cm side=10 chA=P2b chB=P4 chC=P3 paper=holes: n=5 | first A0 B4 C1 | peak mV 1428/1722/1689 | early mV 1428/1722/1689
- angle=210 dist=12 tool=pen drop=2cm side=10 chA=P2b chB=P4 chC=P3 paper=holes: n=5 | first A0 B0 C5 | peak mV 1711/1685/1719 | early mV 1705/1682/1719
- angle=240 dist=12 tool=pen drop=2cm side=10 chA=P2b chB=P4 chC=P3 paper=holes: n=5 | first A0 B0 C5 | peak mV 1715/1249/1745 | early mV 1116/842/1696
- angle=270 dist=12 tool=pen drop=2cm side=10 chA=P2b chB=P4 chC=P3 paper=holes: n=5 | first A0 B0 C5 | peak mV 1258/1076/1713 | early mV 1258/766/1713
- angle=300 dist=12 tool=pen drop=2cm side=10 chA=P2b chB=P4 chC=P3 paper=holes: n=5 | first A0 B0 C5 | peak mV 1343/686/1704 | early mV 1343/685/1704
- angle=330 dist=12 tool=pen drop=2cm side=10 chA=P2b chB=P4 chC=P3 paper=holes: n=5 | first A4 B0 C1 | peak mV 1515/694/1683 | early mV 1471/591/1683
- noise (rms, quiet window) mV <15 kHz 0.8/0.9/0.7 | raw 2.4/2.3/1.9  [A/B/C]
