# T066 led_noise

- date: 2026-12-06 18:26
- setup: C12
- command: `py led_noise.py `
- mode: hands off, no taps; LED ring states off -> arc -> full -> glide -> arc -> off
- per step: LED command, 1 s settle, DIAG 10 s (max |deviation| per 250 ms window), 5 raw 60 ms snapshots (166.7 kS/s per disc)
- LED: warm (255,100,0) x 60/255; arc = 5 LEDs at 0 deg; full = all 24; glide = arc 0 -> 180 -> 0 deg, 400 ms per leg, 50 frames/s; off = ring powered, dark
- code: files-64f4019c21 | cap-1.5 fs=500000 ring=30000 | 3.4.0; MicroPython v1.29.0 on 2026-08-24
