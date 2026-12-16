# T068 live_knuckle

- date: 2026-12-06 18:43
- setup: C12
- command: `py live.py `
- mode: LIVE product loop - double tap -> model -> LED glides to the estimate -> user judges (y = tap inside the lit 5-LED arc, ~+/-30 deg; n = wrong; x = not counted); tags: tool=knuckle dist=12
- model: tap_model random forest trained on T062 + T063 + T065 (skip T062:1-3), 206 taps / 0 double taps, spots 0 15 30 45 60 75 90 105 120 135 150 165 180 195 210 225 240 255 270 285 300 315 330 345; per double tap both taps' probabilities summed, smooth angle
- capture: 166.7 kS/s per disc, snapshots pre 10 / post 15 ms; fast-rise trigger 40 mV, 3 in a row; tap 2 100-400 ms after tap 1; envelope 450 ms
- LED: arc at the last estimate while armed; glide 400 ms between events; brightness 60/255
- code: files-7ebfd044a2 | cap-1.7 fs=500000 ring=30000 | 3.4.0; MicroPython v1.29.0 on 2026-08-24 | Pico heap free 143 KB
