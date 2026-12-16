# T069 live_knuckle

- date: 2026-12-06 18:47
- setup: C12
- command: `py live.py `
- mode: LIVE product loop - double tap -> model -> LED glides to the estimate -> user judges (y = tap inside the lit 5-LED arc, ~+/-30 deg; n = wrong; x = not counted); tags: tool=knuckle dist=12
- model: tap_model random forest trained on T062 + T063 + T065 (skip T062:1-3), 206 taps / 105 double taps (corrected 6 Dec: the script printed 0 here, a variable-reuse bug fixed in live.py), spots 0 15 30 45 60 75 90 105 120 135 150 165 180 195 210 225 240 255 270 285 300 315 330 345; per double tap both taps' probabilities summed, smooth angle
- capture: 166.7 kS/s per disc, snapshots pre 10 / post 15 ms; fast-rise trigger 40 mV, 3 in a row; tap 2 100-400 ms after tap 1; envelope 450 ms
- LED: arc at the last estimate while armed; glide 400 ms between events; brightness 60/255
- code: files-20d17729f9 | cap-1.7a fs=500000 ring=30000 | 3.4.0; MicroPython v1.29.0 on 2026-08-24 | Pico heap free 73 KB

## Summary (automatic)
- 32 events captured; 30 double taps judged: right 12/30 (40 %); not counted 0
- wrong (event: estimate deg): 1: 161, 3: 6, 4: 159, 8: 4, 9: 104, 10: 161, 15: 164, 16: 157, 17: 176, 19: 312, 20: 235, 21: 215, 22: 313, 23: 68, 24: 202, 25: 264, 28: 156, 29: 218
- timing (median): model 21 ms | glide 401 ms | capture received -> arc arrived 477 ms (the capture itself arrives after the 450 ms envelope)
- confidence (max class probability, median): right 0.36 | wrong 0.20
- 32 events, 30 double taps detected (2nd tap 100-400 ms after tap 1, fast-rise trigger 40 mV)  | discs used: ABC
- Pico processing lag (max per event) ms 11 (11-14)  [overrun above 51 ms]
- tool=knuckle dist=12: double 30/32 | gap ms 187 (101-208) | ringing died after ms 175 (28-445) | tap1 first A0 B20 C10, lag A->B us -1432 (-4912--118) | tap2 first A0 B27 C2, lag A->B us -2185 (-7630--76)
