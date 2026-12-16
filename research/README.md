# Research data

Every test is in its own folder, `T###_<name>/`. This page explains the IDs, the files in each folder and the hardware configurations. The test log with dates is in the [main README](../README.md#test-log).

## Test IDs

- IDs run from T001 upwards in the order the tests were done. An ID is never reused. A repeat gets a new ID, and so do failed and abandoned runs, which are kept.
- The folder name is `T###_<short_name>`. Several folders can share a name when the same test was repeated (for example `T094`–`T099`, all called `place_mdf_centre_rot0`).
- The report, the build log and the entries all refer to tests by ID.
- Every test records the hardware setup it used as a config ID (C1, C2, …), listed [below](#hardware-configurations).

[`WORKFLOW.md`](WORKFLOW.md) is the testing workflow agreed at the start (14 Nov 2026). **Its folder layout (§2) is out of date.** In practice:

- Test folders sit directly in `research/`, not in `research/tests/`.
- `tap.py` replaced `run_test.py` from T003 onwards.
- The per-capture table is called `taps.csv` (`manifest.csv` in T001–T002).
- Figures are saved in the test folder itself, not in `figures/` (T001–T002 still use `figures/`).
- Write-ups (`entry.md`) exist only for some tests (see below).

## Files in a test folder

Not every test has every file.

| File | What it is |
|---|---|
| `data/cap_####.npz` | One raw capture (single-tap tests). |
| `data/evt_####.npz` | One raw double-tap event (double-tap tests, `tap.py --double`). |
| `info.md` | Written by `tap.py` when the test ran: date, config, the exact command, the capture settings, the code and firmware version, then an automatic summary of the results. |
| `entry.md` | Write-up, for some tests only. Front matter: `id`, `title`, `date`, `config`, `status` (pass / fail / partial / info / void) and `headline`. Then sections for aim, setup, procedure, observations, results, analysis and decision. |
| `taps.csv` | One row per capture, with its tags and metrics (single-tap tests). |
| `manifest.csv` | The same as `taps.csv`, in T001–T002. |
| `events.csv` | One row per double-tap event, with per-tap metrics for tap 1 and tap 2. |
| `double.json` | Capture settings for a double-tap test (thresholds, gap limits, sample rate, firmware). |
| `test.json`, `results.json`, `observations.md` | T001, T002 and T100: aim and protocol, headline numbers, and the observations I noted during the test. Some later tests also have a `results.json`. |
| `live.csv` | T069–T070: one row per live double tap (estimate, true spot, whether I judged it right or wrong, timings). The raw events are in `data/` as usual. |
| `*.png` | Plots made from the raw data by the analysis code (`code/analysis/`). |

### `cap_####.npz` (single tap)

| Key | Meaning |
|---|---|
| `adc` | uint16, shape (3, N): raw 12-bit ADC counts, rows = discs A, B, C. mV = counts × 3300 / 4096. |
| `fs_per_channel` | Sample rate per disc, Hz (166 667: 500 kS/s shared round-robin between three channels). |
| `skew_us` | Inter-channel skew: B is sampled `skew_us` after A, C 2 × `skew_us` after A (2 µs). Corrected in the analysis. |
| `trigger_index`, `trigger_channel` | Sample index (per channel) and disc (0 = A, 1 = B, 2 = C) where the trigger threshold was first crossed. |
| `threshold_mv` | Trigger threshold relative to the armed baseline. |
| `armed_baseline_counts` | Each disc's resting level when the Pico armed. |
| `fs_measured_agg` | Aggregate sample rate measured on the Pico. |
| `fifo_overflow`, `ring_overrun` | Error flags. Either one makes the capture unusable. |
| `timestamp`, `capture_id` | Laptop time when the capture arrived, and its number in the test. |

### `evt_####.npz` (double tap)

| Key | Meaning |
|---|---|
| `adc1`, `adc2` | Full-speed snapshots (3, N) around tap 1 and tap 2. `adc2` has shape (3, 0) if no second tap came. |
| `trig1`, `trig_ch1`, `trig2`, `trig_ch2` | Trigger sample index and disc for each tap (−1 if there was no tap 2). |
| `env_counts`, `env_t_ms` | 1 ms envelope of the whole event (max \|x − baseline\| per disc) and its time axis. |
| `env_hp_counts` | The same envelope, high-passed (firmware cap-1.3 onwards; shape (3, 0) before that). |
| `gap_ms`, `rearm_ms`, `max_lag_ms` | Time from tap 1 to tap 2, time until the ringing died, and how far the Pico's sample scanning fell behind the ADC (firmware cap-1.4 onwards). |
| `settings` | JSON string: the capture settings for the event. |
| `fs_per_channel`, `skew_us`, `threshold_mv`, `fs_measured_agg`, `fifo_overflow`, `ring_overrun`, `armed_baseline_counts`, `timestamp`, `event_id` | As for `cap_####.npz`. |

Load either type with `numpy.load(path)`, or with `analysis.common` and `analysis.double_tap.load_event`, which also convert the types.

### Metrics in `taps.csv` and `events.csv`

The analysis recomputes these from the raw data whenever it runs. The definitions are in the docstring of [`code/analysis/common.py`](../code/analysis/common.py), together with the version history (metrics v2 and onset v3).

- `peak_mV_X`, `early_mV_X`: largest deviation in the whole burst, and in the 1 ms after the first onset (low-passed at 15 kHz).
- `noise_mV_X`, `snr_X`, `clip_frac_X`: noise in the quiet window, peak / noise, and the fraction of samples at the ADC rails.
- `onset_us_X`, `lag_AB_us`, `lag_BC_us`, `lag_CA_us`: arrival time at each disc relative to the trigger (skew-corrected), and the differences between discs. These are the inputs to the TDOA direction calculation.
- `quality`: `ok`, `not_quiet` or `no_onset`. Analyses only use `ok` captures.
- `tags`, `block`, `angle_deg`, `dist_cm`, `strength`, `flag`, `note`: what was tapped, as tagged when the test ran.
- In `events.csv` these are prefixed `t1_` and `t2_` for the two taps, with `gap_ms`, `rearm_ms` and `double` (1 if a second tap was found).

### Conventions

- **Angles:** 0° is the direction from the centre of the disc triangle towards disc A, and angles increase anticlockwise seen from above, so disc B is at 120° and disc C at 240°.
- **Distances:** cm from the centre of the triangle. `dist=far` means roughly 20–50 cm along the same line (the exact range is given in each test).
- **Times:** UK local time.
- **Disc names:** P1–P6, P2b and F1–F3 are individual piezo discs (see the register). People who joined with a phone are U1–U4.

## Phone-link logs (`code/phone_link/logs/`)

- `events_<start>.jsonl`: the server's event log, one JSON object per line. Every line has a `t` (Unix time, s) and an `event` field, for example `phone_join`, `tap`, `select`, `listen_switch`, `tap_felt` or `gesture`. Phones are identified by the random ID their browser made up for the session (`id`) and a pseudonym (`name`: U1, U2, …).
- `puck_<start>/`: one bridge session. It contains `data/evt_####.npz` and `events.csv` (the same formats as the research tests), `taps.csv` (each tap sent to the server: direction, how far the two taps' directions differ, timings, the server's reply and the phone selected) and `double.json` (settings). Some sessions also have `glow.json` (statistics for the voice glow).
- `recordings/session_<start>/U#_<id>_imu.csv`: each phone's raw motion data for a session (Chrome `devicemotion`, about 60 Hz). Columns: `t_phone_ms` and `t_laptop_ms` (phone and laptop clocks), `ax`, `ay`, `az` (acceleration including gravity, m/s²), `lin_x`, `lin_y`, `lin_z` (without gravity), `rot_alpha`, `rot_beta`, `rot_gamma` (rotation rate, °/s) and `hp_mag` (size of the high-passed acceleration, worked out by the server). The server's `imu_start` events link each file to a phone.
- `calibration.json`: phone angles from the calibration step (an older, superseded way of selecting phones), keyed by browser ID.

Phone microphone recordings are not included (see [Data and privacy](../README.md#data-and-privacy)).

## Hardware configurations

From [`setup_register.json`](setup_register.json), which gives every configuration's full description (sensors, geometry, mounting, surface, front end, ADC, capture settings and baseline).

| Config | Date | Setup |
|---|---|---|
| C1 | 2026-11-14 | Initial bench setup |
| C2 | 2026-11-14 | New disc C, all discs re-taped, 20 ms pre-trigger |
| C3 | 2026-11-17 | Leads taped flat |
| C4 | 2026-11-17 | A and C leads swapped at the breadboard |
| C5 | 2026-11-17 | Strong and weak discs swapped on the desk |
| C6 | 2026-11-17 | Two discs, W + B |
| C7 | 2026-11-17 | Two matched-ish discs on a heavier workshop table, masking tape |
| C8 | 2026-11-18 | Gain 5.7 on A and B, solid dining table at a new location |
| C11 | 2026-12-06 | Three discs on 3D-printed legs, 10 cm triangle on a paper template, new MCP6004 |
| C12 | 2026-12-06 | C11 + 24-LED WS2812B ring (LED noise check) |
| C13 | 2026-12-07 | C12 moved and put back (remount) on the same dining table |
| C14 | 2026-12-07 | C13 turned 90 deg on the table together with the paper template |
| C15 | 2026-12-07 | C14 with one shared load: hollow chess board across the three legs + 500 g mass in the centre |
| C16 | 2026-12-10 | Three new Farnell discs (F1-F3) in the printed frame's feet, 500 g load |
| C17 | 2026-12-10 | C16 with discs F2/F3 swapped back between B and C; table cleared, laptop off the table (placement data set) |
| C18 | 2026-12-10 | C17 with F2/F3 leads swapped (B = F3, C = F2) and tape residue removed from under a disc |
| C19 | 2026-12-12 | C18 puck frame moved to a new surface: MDF plank (half of a table tennis table top) |
| C20 | 2026-12-13 | C19 with the LED ring wired into the printed LED holder (puck frame) and recalibrated |
| C21 | 2026-12-15 | C20 with the LED ring changed and recalibrated; used for the surface sweep (surface given as a tag) |

Not in the register (described only in the `info.md` of the tests that used them): C9 (T019, T020, T021, T022, T023, T034, T035, T036, T037, T038, T039, T040, T041, T042, T043, T044, T045, T046, T047, T048, T049, T050, T051, T052, T053, T054, T055).
