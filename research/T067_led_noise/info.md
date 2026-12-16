# T067 led_noise

- date: 2026-12-06 18:27
- setup: C12
- command: `py led_noise.py `
- mode: hands off, no taps; LED ring states off -> arc -> full -> glide -> arc -> off
- per step: LED command, 1 s settle, DIAG 10 s (max |deviation| per 250 ms window), 5 raw 60 ms snapshots (166.7 kS/s per disc)
- LED: warm (255,100,0) x 60/255; arc = 5 LEDs at 0 deg; full = all 24; glide = arc 0 -> 180 -> 0 deg, 400 ms per leg, 50 frames/s; off = ring powered, dark
- code: files-3c10ba6dee | cap-1.5 fs=500000 ring=30000 | 3.4.0; MicroPython v1.29.0 on 2026-08-24

## Summary (automatic)
- discs A / B / C, mV.  win = max |deviation| per 250 ms DIAG window; rise = fast-rise signal the trigger sees (sample minus mean of previous 2 ms)
- off   (steps 1,6): win median 11.0 / 12.0 / 10.0 | win max 15 / 17 / 13 | raw rms 2.4 / 2.2 / 1.8 | rise rms 2.4 / 2.2 / 1.8 | rise peak (3 in a row) 5.3 / 5.9 / 4.4
- arc   (steps 2,5): win median 10.0 / 12.0 / 9.0 | win max 12 / 15 / 11 | raw rms 2.4 / 2.3 / 1.8 | rise rms 2.4 / 2.2 / 1.8 | rise peak (3 in a row) 6.6 / 5.9 / 4.4
- full  (steps 3): win median 10.0 / 12.0 / 9.0 | win max 11 / 16 / 11 | raw rms 2.5 / 2.3 / 1.9 | rise rms 2.4 / 2.3 / 1.9 | rise peak (3 in a row) 4.6 / 4.9 / 3.0
- glide (steps 4): win median 19.0 / 14.0 / 12.0 | win max 23 / 18 / 15 | raw rms 2.6 / 2.7 / 2.1 | rise rms 2.4 / 2.3 / 1.8 | rise peak (3 in a row) 6.8 / 6.1 / 3.9
- arc vs off: median rise -1.0 / 0.0 / -1.0  (limit < 2); worst window/rise peak 12 / 15 / 11  (limit < 20) -> PASS
- full vs off: median rise -1.0 / 0.0 / -1.0  (limit < 2); worst window/rise peak 11 / 16 / 11  (limit < 20) -> PASS  [info]
- glide vs off: median rise 8.0 / 2.0 / 2.0  (limit < 2); worst window/rise peak 23 / 18 / 15  (limit < 20) -> FAIL  [info]
- figures: led_noise_windows.png, led_noise_spectrum.png
