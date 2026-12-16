# T035 mass_coupling

- date: 2026-12-05 13:02
- setup: C9
- command: `py tap.py mass_coupling --discs AC --thr 60 --wait 3 --config C9`
- blocks: entered live
- discs: AC
- capture: 166.7 kS/s per disc, pre 20 ms, post 30 ms, trigger 60 mV, re-arm wait 3 s
- code: files-dd15c56823 | cap-1.4 fs=500000 ring=30000 | 3.4.0; MicroPython v1.29.0 on 2026-08-24 | metrics v2
