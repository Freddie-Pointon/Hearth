# Double Tap – Testing Workflow Spec

Version 1.0 · 14 Nov 2026 · DESE71003 / HERD IoT (double-tap puck)

This is the single source of truth for how tests are run, stored, analysed and written up.
Claude reads it at the start of any chat that involves testing (see Project instructions).
If the workflow changes, update this file and add a line to the change log at the bottom.

---

## 1. Roles

| Who | Does |
|---|---|
| **User** | Sets up hardware, runs one command per test, taps, types physical observations when prompted, pastes the "done T###" message into chat. |
| **Scripts (laptop)** | Upload firmware, capture, save raw data + metadata, compute metrics, make figures, prompt for observations, copy the "done" message to the clipboard, rebuild the workbook. |
| **Claude** | Writes the code and test protocols (directly into `C:\IoT\code\` via the Filesystem connector); on "done T###" reads the results and observations, analyses them and writes that test's `entry.md`. |

Claude only acts when the user sends a message, so every test ends with one paste.

---

## 2. Folder layout

```
C:\IoT\
  code\                      ← all code (git repo if git is available)
    pico\                    ← MicroPython firmware (main.py etc.)
    run_test.py              ← runs a test end to end
    analysis\                ← one analysis module per test type + shared helpers
    build_workbook.py        ← assembles workbook.html (watch mode)
    start_session.bat        ← starts the builder and opens the workbook
  research\
    WORKFLOW.md              ← this file
    workbook.html            ← THE workbook (generated – never edit by hand)
    setup_register.json      ← hardware configurations C1, C2, …
    tests\
      T001_label_check\
        test.json            ← aim, protocol, config ID, code version, date, capture settings
        data\cap_0001.npz …  ← raw captures (never edited)
        manifest.csv         ← one row per capture (tags + automatic metrics)
        observations.md      ← user's physical observations, timestamped
        figures\*.png        ← figures made by the analysis script
        results.json         ← headline numbers for this test
        entry.md             ← workbook entry written by Claude
  report\                    ← build_log.md + draft report (session logging, unchanged)
```

---

## 3. Test IDs and naming

- IDs are `T001`, `T002`, … and continue from the highest existing folder in `research\tests\` (= the workbook index). Never reuse an ID, even for a failed or abandoned test.
- Folder name: `T###_<short_snake_case_name>`, e.g. `T004_arrival_order`.
- A repeat of an earlier test gets a new ID and says "repeat of T00x" in its aim.
- `run_test.py` assigns the next ID automatically.
- The same ID is used in the workbook, the build log and the report.

---

## 4. Setup register (hardware configurations)

Every test records which configuration it used. Any change to geometry, mounting, circuit, surface or firmware capture settings = new config ID. Stored in `setup_register.json`, shown near the top of the workbook.

**C1 – initial bench setup (14 Nov 2026)**
- Sensors: 3 × piezo discs (brass side down), labelled A, B, C.
- Geometry: equilateral triangle, side ≈ 7.5 cm centre-to-centre (drawn on desk, placement approximate, not individually measured).
- Mounting: black duct tape, coverage differs between discs; leads not taped down. (Known possible source of channel mismatch – revisit if waveforms differ between channels.)
- Surface: wooden desk.
- Front end: MCP6004 unity-gain buffers; 1 MΩ bias to VBIAS (1.65 V divider, 2 × 10 kΩ); 10 kΩ series + 2 × 1N4148 clamps per input; 1 kΩ output resistor; no 2.2 nF anti-alias caps.
- ADC: Pico H. A = physical pin 31 (GP26 / ADC0), B = pin 32 (GP27 / ADC1), C = pin 34 (GP28 / ADC2). Pin 33 is AGND, which is why C skips to 34. T001 checks that each disc is wired to the channel it's labelled as.
- Baseline (slow polling, 12–13 Nov): resting 1663–1667 mV, noise ≈ 9–10 mV, firm tap peaks ≈ 0.7 V.

---

## 5. Environment

- Windows laptop, Python 3.12.7. Always run as `py -m …` / `py script.py` (Scripts folder is not on PATH).
- Packages: numpy, matplotlib, pyserial, mpremote, watchdog.
- Pico H running MicroPython. Scripts find it by USB vendor ID `2e8a` (was COM7 on 14 Nov) – never hard-code the COM port.
- **Thonny must be closed** while scripts run (it holds the port).
- Unplug USB before touching the circuit.

---

## 6. Session procedure (user)

1. Double-click `C:\IoT\code\start_session.bat` → builder starts in watch mode, `workbook.html` opens in the browser (auto-refreshes).
2. Run a test: `py C:\IoT\code\run_test.py <test_name>` (Claude gives the exact command with each new test).
3. The script prints the protocol (aim, what to tap, how many times, pass criteria, what to watch for).
4. Test blocks: type a block tag when asked (e.g. `angle=0 dist=30 strength=firm`). Every capture is saved with the current block's tags.
   - **Enter** – arm for next tap
   - **n** – add a note (timestamped, linked to the last capture)
   - **x** – flag last capture as bad (kept, excluded from analysis)
   - **b** – start a new block
   - **q** – finish the test
5. At the end of each block and at the end of the test, the script asks for physical observations (tape lifting, cable brushed, tap off the mark, people walking past, table knocked, anything odd).
6. The script runs the analysis, saves figures and `results.json`, and copies a ready-made message to the clipboard: `done T### <name>` + headline numbers + observations.
7. Paste it into the chat. Claude writes the entry; the workbook rebuilds itself.

---

## 7. Data formats

**Capture defaults (initial targets – confirmed or revised in T002):**
- ADC round-robin GP26 → GP27 → GP28, 500 kS/s aggregate ≈ 166.7 kS/s per channel (6 µs per channel sample).
- Fixed inter-channel skew 2 µs (corrected in analysis).
- DMA into a ring buffer on the Pico; threshold trigger relative to the resting baseline; each capture ≈ 50 ms including ≈ 10 ms pre-trigger so the first arrival is never lost.
- Only triggered bursts are sent over USB (never continuous streaming – ~1 MB/s exceeds the practical USB serial rate).

**`data\cap_####.npz`:** `adc` uint16 array shape (3, N) in order A, B, C; `fs_per_channel`; `skew_us`; `trigger_index`; `timestamp`; `capture_id`.

**`manifest.csv` columns:** `capture_id, timestamp, block, angle_deg, dist_cm, strength, flag, note, peak_mV_A/B/C, clip_frac_A/B/C, noise_mV_A/B/C, snr_A/B/C, onset_us_A/B/C, lag_AB_us, lag_BC_us, lag_CA_us`
(test-specific extra columns allowed).

**`results.json`:** headline numbers, pass/fail against the test's criteria, list of figures with captions.

**Figures:** PNG, 150 dpi, made by the analysis script (reproducible from code + data).

**Code version:** git commit hash if `C:\IoT\code` is a git repo, otherwise a short hash of the script files – stored in `test.json`.

**Conventions:**
- Angles: 0° = direction from triangle centre to disc A; positive anticlockwise viewed from above.
- Distances: cm from triangle centre.
- Tap strength: light / medium / firm (fingertip tap unless stated).
- Times: local UK time.

---

## 8. Workbook (`research\workbook.html`)

- One self-contained HTML file: all figures embedded (base64), no internet needed, opens in any browser, can be printed to PDF.
- Built by `build_workbook.py` from every `tests\T###_*\entry.md` + figures + `results.json` + `setup_register.json`. Rebuilt automatically whenever any of these change.
- Layout: contents sidebar → test index table (ID, date, test, config, headline result, status) → setup register → one section per test in ID order. Figures click to enlarge; raw-data paths collapsed under each test.
- **Never edited directly** – change the entry, not the HTML.

---

## 9. Entry template (`entry.md`)

```
---
id: T###
title: <short title>
date: YYYY-MM-DD
config: C#
status: pass | fail | partial | info
headline: <one line – the key result>
---

## Aim
What question this test answers (and why now).

## Setup
Config ID, any deviations from it, code version, data path.

## Procedure
What was tapped, where, how many times, block tags used.

## Physical observations
The user's observations, close to their own words.

## Results
Table of key numbers + 1–3 figures: ![caption](figures/<file>.png)

## Analysis
Short paragraph(s): what the results show, anything surprising, limits of the test.

## Decision & next
What this settles and which test comes next.

## Notes (user)
<!-- User's own section. Claude never edits anything here. -->
```

**Edit rules:**
- Claude writes an entry once, after "done T###". To revise it later, Claude reads the current file first and keeps any text the user has changed.
- The `## Notes (user)` section belongs to the user and is never touched.

---

## 10. Claude's steps on "done T###"

1. Read `test.json`, `results.json`, `manifest.csv`, `observations.md` (and the pasted message).
2. If something looks off (flags, odd metrics, surprising result), copy raw captures to the sandbox and check them.
3. Analyse: compare against the pass criteria, relate observations to anomalies, note limits.
4. Write `entry.md` using the template; add/update the config in `setup_register.json` if the setup changed.
5. Reply in chat with: headline, pass/fail, the decision, and the next test (with its command).

---

## 11. Relationship to other logs

- **Workbook** = per-test record: visual, detailed, written after each test.
- **Build log** (`report\build_log.md`, on "log session") = per-chat narrative: what was done, problems, decisions. Refers to tests by ID (e.g. "T003–T005: gain decision, see workbook") instead of repeating results.
- **Draft report** takes its figures and tables from the workbook.

---

## 12. Provisional test plan

| ID | Name | Question |
|---|---|---|
| T001 | `label_check` | Dry run of the whole loop; does tapping beside each disc peak its own channel (A = pin 31/GP26, B = pin 32/GP27, C = pin 34/GP28)? |
| T002 | `burst_capture` | Does DMA capture give sharp onsets, a clean noise floor, and peaks above the slow-polling ~0.7 V? Confirm capture settings. |
| T003 | `gain_headroom` | Firm close taps: clip fraction. Light taps at 30 cm: SNR. → decide G = 1 vs G = 11, and whether 2.2 nF caps are needed. |
| T004 | `arrival_order` | At 0° / 120° / 240° (30 cm), ~10 taps each: does arrival order match geometry? Lags after 2 µs skew correction. |
| T005 | `angle_sweep` | Angle estimate vs true angle around the circle; error in degrees; repeatability. |
| T006 | `puck_geometry` | Repeat T005 with a 4.5–5 cm triangle: accuracy vs size trade-off. |

The plan is updated as results come in.

---

## Change log
- 2026-11-14 – v1.0 created (workflow agreed in chat "contact mic tap localisation – workflow planning").
