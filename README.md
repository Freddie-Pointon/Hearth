# Hearth: a tap-to-talk table puck

Code, data and hardware files for **Hearth**, my individual coursework for DESE71003 Sensing & IoT (Imperial College London, 2026–27).

Freddie Pointon · MEng Design Engineering

The report holds the design decisions and results. This repository holds the evidence behind them: every test's raw data, the code that captured and analysed it, and the files needed to rebuild the hardware.

## Contents

- [Overview](#overview)
- [Data sources](#data-sources)
- [System diagram](#system-diagram)
- [Code map](#code-map)
- [Test log](#test-log)
- [Data and privacy](#data-and-privacy)
- [How to reproduce](#how-to-reproduce)
- [Repository layout](#repository-layout)
- [Links](#links)
- [How this repository was put together](#how-this-repository-was-put-together)
- [Use of AI and earlier HERD work](#use-of-ai-and-earlier-herd-work)

## Overview

Hearth sits in the middle of a table during a group conversation that includes someone who is hard of hearing or Deaf. Anyone who wants to speak double-taps the table in front of them with a pen. Three piezo discs, one in each of Hearth's feet, pick up the tap. The differences in when the tap reaches each disc give its direction, and a warm LED arc turns towards the speaker.

Phones on the table join Hearth by scanning a QR code. When someone taps, the server works out which phone felt the tap through its motion sensors and switches to that phone's microphone. Each phone filters its own audio into a low-bandwidth tactile signal before sending it, so nothing above 500 Hz leaves the phone. The laptop plays the selected phone's signal on HERD's Ohm Stone, a handheld voice-coil haptic aid; a PS5 DualSense controller was used as a stand-in during development.

## Data sources

| Source | Sensor | Rate | Where it is |
|---|---|---|---|
| Table taps | 3 piezo discs → MCP6004 → Pico ADC | 166.7 kS/s per disc, saved as one burst per tap (double taps: two 25 ms snapshots and a 1 ms envelope) | `research/T###_*/data/`, `code/phone_link/logs/puck_*/data/` |
| Phone motion | Accelerometer and gyroscope (Chrome `devicemotion`) | About 60 Hz per phone | `code/phone_link/recordings/` (phone-link sessions), `research/T100_*/data/` |
| Phone microphone | Phone mic → on-phone filter | 16 kHz in, 1 kHz tactile signal out | Streamed live, not kept here (see [Data and privacy](#data-and-privacy)) |
| System events | Server and bridge | One line per event (join, tap, selection, switch) | `code/phone_link/logs/events_*.jsonl`, `puck_*/taps.csv` |

The test dates are in the [test log](#test-log).

## System diagram

```mermaid
flowchart LR
  subgraph puck["Hearth puck"]
    discs["3 piezo discs<br/>(feet A, B, C)"] --> fe["MCP6004<br/>gain stage"] --> pico["Pico H<br/>pico/capture.py"]
    pico --> ring["24-LED ring"]
  end
  pico <-- "USB serial<br/>tap bursts / LED commands" --> bridge["puck_bridge.py<br/>TDOA direction"]
  bridge -- "HTTP POST /api/tap" --> server["server.py<br/>(aiohttp)"]
  server -- "reply: phone selected" --> bridge
  server <-- "WebSockets<br/>control, motion, tactile audio" --> phones["Phones<br/>phone.html + haptic_dsp.js"]
  server -- "WebSocket" --> dash["Dashboard<br/>dashboard.html"]
  server --> haptic["haptic_out.py"] --> ds["Ohm Stone<br/>(DualSense stand-in)"]
```

The Pico sends nothing until it detects a tap, then sends one short burst per tap over USB. The bridge estimates the direction and posts it to the server. The server picks the phone and replies, and only then does the bridge move the LED, so the right microphone is already live when the speaker sees the cue. If the server doesn't answer, the LED still moves. `picolink.py` handles the USB link inside the bridge.

## Code map

All code is in [`code/`](code/). Paths below are relative to it. Everything in `code/` is kept exactly as it was used, so imports and paths still work.

**Final prototype.** These files run in the demo shown in the video.

| File | Role |
|---|---|
| [`pico/capture.py`](code/pico/capture.py) | Pico firmware (MicroPython). Samples the three discs at 500 kS/s using DMA, detects single and double taps, sends one burst per tap, and drives the LED ring. |
| [`picolink.py`](code/picolink.py) | Laptop side of the USB link. Finds the Pico, uploads the firmware, configures and arms it, and receives bursts. Also sends the LED commands. |
| [`phone_link/puck_bridge.py`](code/phone_link/puck_bridge.py) | Owns the Pico's port. Works out the direction of each double tap (TDOA), posts it to the server and moves the LED. Logs every session in `phone_link/logs/puck_*`. |
| [`phone_link/server.py`](code/phone_link/server.py) | Phone-link server. Serves the dashboard, handles phones joining (QR code and session token), picks a phone from motion data, routes audio and writes event logs (`phone_link/logs/events_*.jsonl`). |
| [`phone_link/beats.py`](code/phone_link/beats.py) | Detects the beats in speech that drive the LED glow in voice mode. |
| [`phone_link/haptic_out.py`](code/phone_link/haptic_out.py) | Plays the selected phone's tactile signal on a sound output: the Ohm Stone, or the DualSense actuators used as a stand-in. |
| [`phone_link/static/`](code/phone_link/static/) | `phone.html` (the phone page), `haptic_dsp.js` (the on-phone filter), `dashboard.html`, `hearth.css` and fonts. `mic.html` belongs to `mic_test.py` (see the tools below). |
| [`analysis/common.py`](code/analysis/common.py), [`angle.py`](code/analysis/angle.py), [`double_tap.py`](code/analysis/double_tap.py) | Signal processing shared by the bridge and the tests: per-disc onset picking (`common.py`), plane-wave TDOA direction (`angle.py`) and double-tap event handling (`double_tap.py`). |

The bridge also imports one function from `tap.py` (`sharp_peak_mv`, the gate that rejects knocks and footsteps), so `tap.py` has to be present for the bridge to run.

**Test and analysis tools.** These were used to develop and test Hearth. They are not part of the final product.

| File | Role |
|---|---|
| [`tap.py`](code/tap.py) | Runs a test: captures taps in tagged blocks, saves raw data, writes `info.md` and the standard plots. `--replot T###` re-analyses an existing test. |
| [`placement.py`](code/placement.py) | Runs `tap.py` with the blocks for one placement of the placement data set (T088 onwards). |
| [`run_test.py`](code/run_test.py) | The first test runner (T001–T002), later replaced by `tap.py`. |
| [`live.py`](code/live.py) | The live loop with the learned model (tap → model → LED → right or wrong?), used for T068–T070. |
| [`check_pico.py`](code/check_pico.py) | Smoke test for the firmware and USB link. |
| [`led_calibrate.py`](code/led_calibrate.py), [`led_noise.py`](code/led_noise.py) | LED ring numbering, and whether the ring adds noise to the discs (T066–T067). |
| [`build_workbook.py`](code/build_workbook.py), [`start_session.bat`](code/start_session.bat), [`plotstyle.py`](code/plotstyle.py) | The local test workbook (an HTML page built from the test folders), the script that starts a test session, and the shared plot style. |
| [`analysis/`](code/analysis/) (other modules) | One module per test type or study: `label_check` (T001), `c2_baseline` (T002), `standard_plots`, `tap_model` (the learned direction model), `mount_checks`, `mass_checks`, `filter_sweep`, `placement_model`, `placement_studies`, `randomisation_test`, `phone_imu_sweep` (T100). Each module's docstring says which tests it reproduces. |
| [`phone_link/mic_test.py`](code/phone_link/mic_test.py), [`pico/led_test.py`](code/pico/led_test.py) | First bring-up of phone microphone streaming and the LED ring. |
| [`export_repo.py`](code/export_repo.py) | Builds this repository from the working folder (see [How this repository was put together](#how-this-repository-was-put-together)). |

## Test log

Every test has its own folder in [`research/`](research/), named `T###_<name>`. The report refers to tests by these IDs. Dates, configurations and capture counts come from each folder. **Config** is the hardware setup, defined in [`research/setup_register.json`](research/setup_register.json). **Captures** counts the raw tap recordings saved in the test's `data/` folder; "–" means none were saved. A "–" under Config means none was recorded at the time (T024–T033 were logged as "C?"). C10 was reserved for a change that was never made. File formats are described in [`research/README.md`](research/README.md).

### Phase 1 · Capture & front end (T001–T010)

Bringing up the Pico's burst-capture firmware and the piezo front end on a desk: channel labels, baseline, lead and disc swaps, and the first double-tap captures.

| ID | Date | Title | Config | Captures | Folder |
|---|---|---|---|---|---|
| T001 | 2026-11-14 | Label check - dry run of the whole loop | C1 | 30 | [T001_label_check](research/T001_label_check/) |
| T002 | 2026-11-14 | C2 baseline - sensor balance and gain sizing | C2 | 45 | [T002_c2_baseline](research/T002_c2_baseline/) |
| T003 | 2026-11-17 | Taped leads - is the pre-tap hump still there? | C3 | 3 | [T003_taped_leads](research/T003_taped_leads/) |
| T004 | 2026-11-17 | Lead swap - false start | C4 | 1 | [T004_lead_swap](research/T004_lead_swap/) |
| T005 | 2026-11-17 | Lead swap A/C - electronics or disc? | C4 | 6 | [T005_lead_swap](research/T005_lead_swap/) |
| T006 | 2026-11-17 | Disc swap - disc or desk position? | C5 | 6 | [T006_disc_swap](research/T006_disc_swap/) |
| T007 | 2026-11-17 | Two discs (W + B) - does the time difference flip sign? | C6 | 18 | [T007_two_disc](research/T007_two_disc/) |
| T008 | 2026-11-17 | Double-tap detection, first run (cap-1.1) | C6 | 10 | [T008_double_tap](research/T008_double_tap/) |
| T009 | 2026-11-17 | Double tap with 100-400 ms window (cap-1.2) | C6 | 10 | [T009_double_tap](research/T009_double_tap/) |
| T010 | 2026-11-17 | Fast-rise trigger (cap-1.3) - Pico too slow | C6 | 20 | [T010_double_tap](research/T010_double_tap/) |

### Phase 2 · Tables & gain (T011–T023)

Two discs on heavier tables, with the x5.7 gain stage from T014 on: chasing channel B's noise and comparing soft, firm, finger and pen taps.

| ID | Date | Title | Config | Captures | Folder |
|---|---|---|---|---|---|
| T011 | 2026-11-17 | Two discs on a heavier workshop table - does the surface change the lags? | C7 | 20 | [T011_table2_two_disc](research/T011_table2_two_disc/) |
| T012 | 2026-11-17 | Second run of the two-disc test on the workshop table - beyond-B knocks are slow pushes | C7 | 15 | [T012_table2_two_disc](research/T012_table2_two_disc/) |
| T013 | 2026-11-17 | Light and medium taps beyond A with a 20 mV trigger - they trigger but cannot be timed | C7 | 10 | [T013_light_taps](research/T013_light_taps/) |
| T014 | 2026-11-18 | Two discs on the dining table with gain 5.7 - B's gain stage miswired | C8 | 30 | [T014_table3_two_disc](research/T014_table3_two_disc/) |
| T015 | 2026-11-18 | Light taps with both gain stages working - 31 kHz noise on B, no tap counted | C8 | 51 | [T015_table3_two_disc](research/T015_table3_two_disc/) |
| T016 | 2026-11-18 | Firm fingertip taps on the dining table - no timing information in the signal | C8 | 30 | [T016_table3_firm](research/T016_table3_firm/) |
| T017 | 2026-11-18 | Sharp pen-end taps on the dining table - clean timing | C8 | 15 | [T017_table3_sharp](research/T017_table3_sharp/) |
| T018 | 2026-11-18 | `pen_double` | C8 | 15 | [T018_pen_double](research/T018_pen_double/) |
| T019 | 2026-11-19 | `table3_sharp_lownoise` | C9 | 15 | [T019_table3_sharp_lownoise](research/T019_table3_sharp_lownoise/) |
| T020 | 2026-11-19 | `lead_swap` | C9 | 5 | [T020_lead_swap](research/T020_lead_swap/) |
| T021 | 2026-11-19 | `lead_swap` | C9 | 5 | [T021_lead_swap](research/T021_lead_swap/) |
| T022 | 2026-11-19 | `lead_swap` | C9 | 5 | [T022_lead_swap](research/T022_lead_swap/) |
| T023 | 2026-11-19 | `finger_double` | C9 | 15 | [T023_finger_double](research/T023_finger_double/) |

### Phase 3 · Mounting & coupling (T024–T055)

How each disc's mounting and load (tape, masses, legs, swapping and matching discs) changes its response and arrival times.

| ID | Date | Title | Config | Captures | Folder |
|---|---|---|---|---|---|
| T024 | 2026-12-03 | `ab_check` | – | 15 | [T024_ab_check](research/T024_ab_check/) |
| T025 | 2026-12-03 | `ab_check` | – | 15 | [T025_ab_check](research/T025_ab_check/) |
| T026 | 2026-12-03 | `ab_check` | – | 15 | [T026_ab_check](research/T026_ab_check/) |
| T027 | 2026-12-03 | `abc_check` | – | 25 | [T027_abc_check](research/T027_abc_check/) |
| T028 | 2026-12-03 | `abc_check` | – | 25 | [T028_abc_check](research/T028_abc_check/) |
| T029 | 2026-12-03 | `abc_remount` | – | 25 | [T029_abc_remount](research/T029_abc_remount/) |
| T030 | 2026-12-03 | `abc_remount` | – | 25 | [T030_abc_remount](research/T030_abc_remount/) |
| T031 | 2026-12-03 | `sweep40` | – | 6 | [T031_sweep40](research/T031_sweep40/) |
| T032 | 2026-12-03 | `sweep40` | – | 45 | [T032_sweep40](research/T032_sweep40/) |
| T033 | 2026-12-03 | `weight_A_sweep` | – | 32 | [T033_weight_A_sweep](research/T033_weight_A_sweep/) |
| T034 | 2026-12-05 | `range_check` | C9 | 7 | [T034_range_check](research/T034_range_check/) |
| T035 | 2026-12-05 | `mass_coupling` | C9 | – | [T035_mass_coupling](research/T035_mass_coupling/) |
| T036 | 2026-12-05 | `mass_coupling` | C9 | – | [T036_mass_coupling](research/T036_mass_coupling/) |
| T037 | 2026-12-05 | `range_check` | C9 | 6 | [T037_range_check](research/T037_range_check/) |
| T038 | 2026-12-05 | `range_check` | C9 | 7 | [T038_range_check](research/T038_range_check/) |
| T039 | 2026-12-05 | `range_check` | C9 | 5 | [T039_range_check](research/T039_range_check/) |
| T040 | 2026-12-05 | `range_check` | C9 | 15 | [T040_range_check](research/T040_range_check/) |
| T041 | 2026-12-05 | `range_check` | C9 | 6 | [T041_range_check](research/T041_range_check/) |
| T042 | 2026-12-05 | `finger_mass` | C9 | 11 | [T042_finger_mass](research/T042_finger_mass/) |
| T043 | 2026-12-05 | `finger_mass` | C9 | 10 | [T043_finger_mass](research/T043_finger_mass/) |
| T044 | 2026-12-05 | `finger_side_C` | C9 | 10 | [T044_finger_side_C](research/T044_finger_side_C/) |
| T045 | 2026-12-05 | `finger_mass_both` | C9 | 20 | [T045_finger_mass_both](research/T045_finger_mass_both/) |
| T046 | 2026-12-05 | `lead_swap_finger` | C9 | 20 | [T046_lead_swap_finger](research/T046_lead_swap_finger/) |
| T047 | 2026-12-05 | `location_swap_finger` | C9 | 21 | [T047_location_swap_finger](research/T047_location_swap_finger/) |
| T048 | 2026-12-05 | `foot_fixed_finger` | C9 | 20 | [T048_foot_fixed_finger](research/T048_foot_fixed_finger/) |
| T049 | 2026-12-06 | `disc_match_P3` | C9 | 25 | [T049_disc_match_P3](research/T049_disc_match_P3/) |
| T050 | 2026-12-06 | `disc_match_P1` | C9 | 3 | [T050_disc_match_P1](research/T050_disc_match_P1/) |
| T051 | 2026-12-06 | `disc_match_P2b` | C9 | 20 | [T051_disc_match_P2b](research/T051_disc_match_P2b/) |
| T052 | 2026-12-06 | `disc_match_P5` | C9 | 20 | [T052_disc_match_P5](research/T052_disc_match_P5/) |
| T053 | 2026-12-06 | `disc_match_P6` | C9 | 20 | [T053_disc_match_P6](research/T053_disc_match_P6/) |
| T054 | 2026-12-06 | `ref_swap_P4` | C9 | 20 | [T054_ref_swap_P4](research/T054_ref_swap_P4/) |
| T055 | 2026-12-06 | `load_swap` | C9 | 20 | [T055_load_swap](research/T055_load_swap/) |

### Phase 4 · Learned direction model (T056–T065)

Three discs in a 10 cm triangle on printed legs, double-tap sweeps every 30 deg with pen, finger and knuckle, used to train and test a learned direction model.

| ID | Date | Title | Config | Captures | Folder |
|---|---|---|---|---|---|
| T056 | 2026-12-06 | `tri_label` | C11 | 16 | [T056_tri_label](research/T056_tri_label/) |
| T057 | 2026-12-06 | `tri_label_B` | C11 | 5 | [T057_tri_label_B](research/T057_tri_label_B/) |
| T058 | 2026-12-06 | `tri_sweep30` | C11 | 61 | [T058_tri_sweep30](research/T058_tri_sweep30/) |
| T059 | 2026-12-06 | `tri_double30` | C11 | 36 | [T059_tri_double30](research/T059_tri_double30/) |
| T060 | 2026-12-06 | `tri_finger30` | C11 | 36 | [T060_tri_finger30](research/T060_tri_finger30/) |
| T061 | 2026-12-06 | `tri_finger30b` | C11 | 36 | [T061_tri_finger30b](research/T061_tri_finger30b/) |
| T062 | 2026-12-06 | `tri_knuckle30` | C11 | 36 | [T062_tri_knuckle30](research/T062_tri_knuckle30/) |
| T063 | 2026-12-06 | `tri_knuckle30b` | C11 | 36 | [T063_tri_knuckle30b](research/T063_tri_knuckle30b/) |
| T064 | 2026-12-06 | `tri_between` | C11 | 18 | [T064_tri_between](research/T064_tri_between/) |
| T065 | 2026-12-06 | `tri_between_full` | C11 | 36 | [T065_tri_between_full](research/T065_tri_between_full/) |

### Phase 5 · LED ring & live loop (T066–T070)

Checking that the LED ring adds no noise to the discs, then running the live tap -> model -> LED loop.

| ID | Date | Title | Config | Captures | Folder |
|---|---|---|---|---|---|
| T066 | 2026-12-06 | `led_noise` | C12 | – | [T066_led_noise](research/T066_led_noise/) |
| T067 | 2026-12-06 | LED ring noise check - arc, full ring and glide vs off (hands off) | C12 | – | [T067_led_noise](research/T067_led_noise/) |
| T068 | 2026-12-06 | `live_knuckle` | C12 | – | [T068_live_knuckle](research/T068_live_knuckle/) |
| T069 | 2026-12-06 | `live_knuckle` | C12 | 32 | [T069_live_knuckle](research/T069_live_knuckle/) |
| T070 | 2026-12-06 | `live_knuckle` | C12 | 31 | [T070_live_knuckle](research/T070_live_knuckle/) |

### Phase 6 · Robustness & rig frame (T071–T093)

Remounting, turning and loading the rig, moving to the printed frame with new discs, and a placement data set at several orientations on one table.

| ID | Date | Title | Config | Captures | Folder |
|---|---|---|---|---|---|
| T071 | 2026-12-07 | Remount check - yesterday's knuckle model after the setup was moved and put back | C13 | 36 | [T071_remount_knuckle](research/T071_remount_knuckle/) |
| T072 | 2026-12-07 | Abandoned start of the second training run on C13 | C13 | 1 | [T072_remount_knuckle_b](research/T072_remount_knuckle_b/) |
| T073 | 2026-12-07 | Second knuckle training run on C13 (lighter taps) - the mount drifts without moving | C13 | 36 | [T073_remount_knuckle_b](research/T073_remount_knuckle_b/) |
| T074 | 2026-12-07 | Abandoned first attempt at the mixed-force training run on C13 | C13 | 32 | [T074_remount_knuckle_c](research/T074_remount_knuckle_c/) |
| T075 | 2026-12-07 | Mixed-force knuckle run on C13 - two runs from today generalise to a fresh run | C13 | 36 | [T075_remount_knuckle_c](research/T075_remount_knuckle_c/) |
| T076 | 2026-12-07 | Setup turned 90° on the table - models from earlier mounts vs a short calibration | C14 | 36 | [T076_spin90_knuckle](research/T076_spin90_knuckle/) |
| T077 | 2026-12-07 | Baseline before the 500 g load test - per-leg loads, nothing touched since T076 | C14 | 36 | [T077_mass_base_knuckle](research/T077_mass_base_knuckle/) |
| T078 | 2026-12-07 | Abandoned first start of the plate + 500 g run | C15 | 1 | [T078_mass_plate500_knuckle](research/T078_mass_plate500_knuckle/) |
| T079 | 2026-12-07 | Hollow chess board over the three legs + 500 g mass resting loose on it | C15 | 30 | [T079_mass_plate500_knuckle](research/T079_mass_plate500_knuckle/) |
| T080 | 2026-12-07 | Same board + 500 g, mass taped to the board - is the wobble a loose mass or the load? | C15 | 30 | [T080_mass_plate500_taped_knuckle](research/T080_mass_plate500_taped_knuckle/) |
| T081 | 2026-12-10 | Farnell discs F1-F3 - capacitance and leakage on the meter | – | – | [T081_farnell_disc_check](research/T081_farnell_disc_check/) |
| T082 | 2026-12-10 | First run on the printed frame with the new Farnell discs - six-spot knuckle double taps | C16 | 30 | [T082_frame_farnell_knuckle](research/T082_frame_farnell_knuckle/) |
| T083 | 2026-12-10 | Frame lifted and put back in the same place - does the T082 model still work? | C16 | 30 | [T083_frame_farnell_reseat](research/T083_frame_farnell_reseat/) |
| T084 | 2026-12-10 | Frame and template turned 90 deg on the table - does direction still work? | C16 | 30 | [T084_frame_farnell_rot90](research/T084_frame_farnell_rot90/) |
| T085 | 2026-12-10 | Channel balance check after moving channel B to op-amp D - six-spot knuckle double taps | C17 | 30 | [T085_frame_ampD_knuckle](research/T085_frame_ampD_knuckle/) |
| T086 | 2026-12-10 | Balance check C18 - aborted start (no events) | C18 | – | [T086_balance_c18](research/T086_balance_c18/) |
| T087 | 2026-12-10 | Balance check after the tape fix (C18) - six-spot knuckle double taps | C18 | 30 | [T087_balance_c18](research/T087_balance_c18/) |
| T088 | 2026-12-10 | Placement centre_r0, first attempt (random order) - stopped after 12 events | C18 | 12 | [T088_place_centre_rot0](research/T088_place_centre_rot0/) |
| T089 | 2026-12-10 | Placement data set 1/8 - centre of the table, rot 0 (sweep, knuckle/finger x near/far x soft/medium/hard) | C18 | 144 | [T089_place_centre_rot0](research/T089_place_centre_rot0/) |
| T090 | 2026-12-10 | Placement data set 2/8 - centre of the table, rot 90 | C18 | 144 | [T090_place_centre_rot90](research/T090_place_centre_rot90/) |
| T091 | 2026-12-10 | Placement data set 3/8 - centre of the table, rot 180 | C18 | 144 | [T091_place_centre_rot180](research/T091_place_centre_rot180/) |
| T092 | 2026-12-10 | Placement data set 4/8 - centre, rot 270 (disc A fault - excluded from the main training set) | C18 | 144 | [T092_place_centre_rot270](research/T092_place_centre_rot270/) |
| T093 | 2026-12-10 | Placement data set 4/8 (repeat) - centre, rot 270 | C18 | 144 | [T093_place_centre_rot270](research/T093_place_centre_rot270/) |

### Phase 7 · Final table, pen TDOA (T094–T099)

Pen double taps on an MDF board scored with plain TDOA (no training), including the onset-picking changes and objects on the table.

| ID | Date | Title | Config | Captures | Folder |
|---|---|---|---|---|---|
| T094 | 2026-12-12 | Pen sweep on the MDF plank - first start, stopped and restarted as T095 | C19 | 18 | [T094_place_mdf_centre_rot0](research/T094_place_mdf_centre_rot0/) |
| T095 | 2026-12-12 | First pen double-tap sweep on the MDF plank (C19) - near 12 cm and far 40-50 cm, plain plane-wave TDOA | C19 | 72 | [T095_place_mdf_centre_rot0](research/T095_place_mdf_centre_rot0/) |
| T096 | 2026-12-12 | Repeat of T095 with the footstep gate - and why far pen taps fail (early ripple) | C19 | 79 | [T096_place_mdf_centre_rot0](research/T096_place_mdf_centre_rot0/) |
| T097 | 2026-12-12 | Pen sweep repeat - first start, stopped and restarted as T098 | C19 | 4 | [T097_place_mdf_centre_rot0](research/T097_place_mdf_centre_rot0/) |
| T098 | 2026-12-12 | Confirmation run for onset v3 (15 % shared threshold) - pen double taps on the MDF plank | C19 | 82 | [T098_place_mdf_centre_rot0](research/T098_place_mdf_centre_rot0/) |
| T099 | 2026-12-12 | Far pen double taps with place settings on the table (plates, glasses, cutlery, a phone) - first run with onset v3 live | C19 | 40 | [T099_place_mdf_centre_rot0](research/T099_place_mdf_centre_rot0/) |

### Phase 8 · Phones & gestures (T100–T103)

Whether phones on the table can feel a tap (to pick the speaker's phone), and whether a double tap on one of Hearth's own feet can be told apart from a table tap.

| ID | Date | Title | Config | Captures | Folder |
|---|---|---|---|---|---|
| T100 | 2026-12-12 | Can a phone on the table feel a pen double tap? (phone motion-sensor sweep) | C19 | 12 | [T100_phone_imu_sweep](research/T100_phone_imu_sweep/) |
| T101 | 2026-12-13 | Foot double tap vs table double tap - can a tap on one of Hearth's feet be told apart? | C20 | 46 | [T101_foot_vs_table](research/T101_foot_vs_table/) |
| T102 | 2026-12-15 | `foot_check` | C21 | – | [T102_foot_check](research/T102_foot_check/) |
| T103 | 2026-12-15 | Foot check after the LED ring change - did any disc or foot move? | C21 | 9 | [T103_foot_check](research/T103_foot_check/) |

### Phase 9 · Other surfaces (T104–T108)

The same pen-tap TDOA test on an IKEA desk, an oak table and granite.

| ID | Date | Title | Config | Captures | Folder |
|---|---|---|---|---|---|
| T104 | 2026-12-15 | `place_ikea_desk_centre_rot0` | C21 | 15 | [T104_place_ikea_desk_centre_rot0](research/T104_place_ikea_desk_centre_rot0/) |
| T105 | 2026-12-15 | Surface sweep 1 - IKEA study desk, pen double taps at 25 cm, no calibration | C21 | 39 | [T105_place_ikea_desk_centre_rot0](research/T105_place_ikea_desk_centre_rot0/) |
| T106 | 2026-12-15 | Surface sweep 2 - oak table with grain, pen double taps at 25 cm, no calibration | C21 | 38 | [T106_place_oak_centre_rot0](research/T106_place_oak_centre_rot0/) |
| T107 | 2026-12-15 | Surface sweep 3 - granite worktop, pen double taps at 25 cm, no calibration | C21 | 36 | [T107_place_granite_centre_rot0](research/T107_place_granite_centre_rot0/) |
| T108 | 2026-12-15 | Surface sweep 2b - oak table, other side of the table, pen double taps at 25 cm, no calibration | C21 | 38 | [T108_place_oak_centre_rot0](research/T108_place_oak_centre_rot0/) |

Full write-ups exist for 54 tests; the rest have an automatic summary (info.md) generated at capture time.

## Data and privacy

- **Tap data.** Every test's raw captures are in `research/T###_*/data/` as `.npz` files, alongside the per-tap tables and plots made from them. The phone-link sessions are in `code/phone_link/logs/`, both the server's event logs and each bridge session's raw captures. Formats are described in [`research/README.md`](research/README.md).
- **People.** Everyone who joined with a phone gave consent. Everyone, me included, appears as U1, U2 and so on, with each person keeping the same pseudonym in every file. (P1–P6, P2b and F1–F3 are names of piezo discs, not people.) Browser user-agent strings, the microphone device IDs reported by the browser and tunnel URLs have been removed from the logs. Each phone keeps the random ID its browser made up for the session, so its events can be followed through a log.
- **Audio.** The phone microphone recordings are not included, because they contain other people's voices. This affects the phone-link sessions and test T100. The phones' raw motion data from the phone-link sessions is included, in `code/phone_link/recordings/session_*/U#_<id>_imu.csv`; only the audio files were left out. T100's figures and tables were regenerated from the pseudonymised data.
- **Re-running T100.** `py code\analysis\phone_imu_sweep.py research\T100_phone_imu_sweep` redoes the motion-sensor part (`phone_response.csv`, `response_vs_angle.png`, `timing_example.png`), then stops with an error at the microphone step, because the recordings are withheld. The nearest-phone comparison (`nearest_phone.csv`) uses the microphones too, so it can't be re-run from here.

## How to reproduce

Run all commands from the repository root with Python 3.12. Capturing was done on Windows: `tap.py`'s keyboard controls use `msvcrt`, and `start_session.bat` and some usage notes in the docstrings assume the code is in `C:\IoT\code`. Re-running analyses works on any OS.

1. **Install the packages:** `py -m pip install -r requirements.txt`
2. **Build the hardware:** [`hardware/`](hardware/) has the pin-out, the schematic of one disc channel, the LED wiring and the 3D-printed parts.
3. **Flash the Pico.** Install MicroPython on a Raspberry Pi Pico H (v1.29.0 was used) and close Thonny, because it holds the port. Every laptop tool uploads `pico/capture.py` itself when it starts: it is compiled with `mpy-cross` if that is installed, then copied with `mpremote`. To flash by hand:
   `py -m mpremote connect auto fs cp code/pico/capture.py :capture.py`
   There is no `main.py`. `picolink.py` starts the firmware over the raw REPL. Check the whole chain with `py code\check_pico.py`.
4. **Run the prototype.** In one terminal, run `py code\phone_link\server.py --tunnel`. This needs `cloudflared`. Without `--tunnel` it runs on the local network, and each phone's Chrome then needs the laptop's address added under `chrome://flags/#unsafely-treat-insecure-origin-as-secure`. In a second terminal, run `py code\phone_link\puck_bridge.py`. Open `http://localhost:8000/dashboard` on the laptop and scan its QR code with each phone.
5. **Re-run an analysis on a test folder.** `py code\tap.py --replot T098` recomputes every capture's metrics, the `info.md` summary and the plots from the raw data in `research/T098_*/data/`. The results overwrite the files in that folder, so `git diff` shows any differences. It also rebuilds a local `research/workbook.html`, which is ignored by git. Numbers that combine several tests are reproduced by the study modules, run from `code/`, for example `cd code` then `py -m analysis.mount_checks`.

## Repository layout

```
code/          all code, laid out as it was used (see the code map)
research/      one folder per test, T001–T108, plus setup_register.json and WORKFLOW.md
hardware/      pin-out and wiring figures, cad/ (3D-printed parts as STL)
report/        the report PDF and build_log.md (a dated log of every working session)
```

## Links

- Report: [report/Hearth_report.pdf](report/Hearth_report.pdf)
- Video: [YouTube](https://youtu.be/jyTSHs9HQyU)
- Build log: [report/build_log.md](report/build_log.md)
- Test formats and hardware configurations: [research/README.md](research/README.md)

## How this repository was put together

This repository was put together after development finished. `code/export_repo.py` copied it from my working folder, pseudonymised the logs and generated the test log above. The commit dates therefore show when the repository was created, not when the work was done. The real timeline is given by the test dates, which come from each test's `info.md` or `entry.md`, written when the test ran, and by the dated entries in [`report/build_log.md`](report/build_log.md).

## Use of AI and earlier HERD work

**AI.** I used Claude (Anthropic, through claude.ai, November–December 2026) as a copilot. It wrote the code under my direction and review, and acted as a copilot while I modelled the 3D-printed parts in CAD. It helped run and log the tests, writing the workbook entries (`entry.md`) and the build log from my data and observations. It ran analysis scripts on my data (including re-scoring earlier runs for the Toffee comparison) and built figures and plotting scripts. It helped draft the report's prose from my notes, results and decisions, laid it out, and reviewed the final report against the brief and marking criteria, fact-checking its numbers against my logs, checking the references and proposing corrections, rewrites and cuts, each of which I reviewed and approved. All design decisions, the interpretation of results and the conclusions are my own, and I have checked and edited all AI-assisted text.

**Earlier HERD work.** Hearth builds on two pieces of work by HERD, a startup I co-founded, from before this module. The Ohm Stone's speech-to-vibration filter (I helped build it last year) is reimplemented in `phone_link/static/haptic_dsp.js`, using the stone firmware's filter coefficients, noise gate and gain. `phone_link/haptic_out.py` drives its output the same way as HERD's DualSense test rig. The Ohm Stone itself is HERD hardware and Hearth does not change it. Neither the stone's firmware nor the rig's code is included here. Everything else in this repository was designed and built for this module.

The Titillium Web fonts in `phone_link/static/fonts/` are third-party, used under the SIL Open Font License (licence file included).
